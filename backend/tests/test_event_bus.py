import asyncio
from collections.abc import AsyncIterator
from uuid import UUID

import pytest

from mimir_backend.event_bus import (
    InProcessRunEventBus,
    RunEvent,
    RunEventPublisher,
    RunEventSubscriber,
    SubscriptionOverflow,
)
from mimir_backend.inference import (
    Completed,
    EventPayload,
    InferenceEvent,
    Started,
    TextDelta,
    Usage,
)

pytestmark = pytest.mark.asyncio

OWNER = UUID(int=1)
OTHER_OWNER = UUID(int=2)
RUN = UUID(int=3)
OTHER_RUN = UUID(int=4)
JOB = UUID(int=5)
CORRELATION = UUID(int=6)


def run_event(
    sequence: int,
    *,
    user_id: UUID = OWNER,
    run_id: UUID = RUN,
    payload: EventPayload | None = None,
) -> RunEvent:
    return RunEvent(
        user_id=user_id,
        job_id=JOB,
        correlation_id=CORRELATION,
        event=InferenceEvent(
            run_id=run_id, sequence=sequence, payload=payload or TextDelta(text="δ")
        ),
    )


async def test_fan_out_preserves_typed_events_and_order() -> None:
    bus = InProcessRunEventBus()
    publisher: RunEventPublisher = bus
    subscriber: RunEventSubscriber = bus
    events = [
        run_event(1, payload=Started()),
        run_event(2, payload=TextDelta(text="界 🦉")),
        run_event(3, payload=Usage(input_tokens=4, output_tokens=2)),
        run_event(4, payload=Completed()),
    ]

    async def collect(stream: AsyncIterator[RunEvent]) -> list[RunEvent]:
        received: list[RunEvent] = []
        async for event in stream:
            received.append(event)
            if len(received) == len(events):
                break
        return received

    async with (
        asyncio.timeout(5),
        subscriber.subscribe(user_id=OWNER, run_id=RUN) as first,
        subscriber.subscribe(user_id=OWNER, run_id=RUN) as second,
        asyncio.TaskGroup() as consumers,
    ):
        first_received = consumers.create_task(collect(first))
        second_received = consumers.create_task(collect(second))
        for event in events:
            publisher.publish(event)

    assert first_received.result() == second_received.result() == events
    assert "界 🦉" not in repr(events[1])


async def test_exact_buffer_limit_allows_256_pending_events() -> None:
    bus = InProcessRunEventBus()
    events = [run_event(sequence) for sequence in range(1, 257)]
    async with asyncio.timeout(5), bus.subscribe(user_id=OWNER, run_id=RUN) as stream:
        for event in events:
            bus.publish(event)
        assert [await anext(stream) for _ in events] == events


async def test_event_published_without_subscribers_is_not_replayed() -> None:
    bus = InProcessRunEventBus()
    bus.publish(run_event(1, payload=Started()))
    assert bus._subscriptions == {}
    async with asyncio.timeout(5), bus.subscribe(user_id=OWNER, run_id=RUN) as stream:
        event = run_event(2)
        bus.publish(event)
        assert await anext(stream) == event


async def test_overflow_disconnects_only_slow_consumer_and_does_not_replay() -> None:
    bus = InProcessRunEventBus()
    async with (
        asyncio.timeout(5),
        bus.subscribe(user_id=OWNER, run_id=RUN) as healthy,
        bus.subscribe(user_id=OWNER, run_id=RUN) as slow,
    ):
        closed = asyncio.create_task(slow.wait_closed())
        # Leave the slow queue unread. Each publish completes before either
        # consumer can run again, even when the slow queue is full.
        for sequence in range(1, 258):
            event = run_event(sequence)
            bus.publish(event)
            assert await anext(healthy) == event
            assert not healthy.closed
            if sequence == 256:
                assert not slow.closed

        await closed
        assert slow.closed

        # Older buffered events are discarded immediately with the attachment.
        with pytest.raises(SubscriptionOverflow):
            await anext(slow)

        async with bus.subscribe(user_id=OWNER, run_id=RUN) as replacement:
            event = run_event(258, payload=Completed())
            bus.publish(event)
            assert await anext(healthy) == event
            assert await anext(replacement) == event


async def test_overflow_unregisters_last_subscriber_before_context_exit() -> None:
    bus = InProcessRunEventBus()
    async with asyncio.timeout(5), bus.subscribe(user_id=OWNER, run_id=RUN) as slow:
        for sequence in range(1, 258):
            bus.publish(run_event(sequence))
        assert bus._subscriptions == {}  # Immediate removal while the context lives.
        with pytest.raises(SubscriptionOverflow):
            await anext(slow)


async def test_isolates_owner_and_run_even_when_one_id_matches() -> None:
    bus = InProcessRunEventBus()
    own_event = run_event(1)
    other_owners_event = run_event(1, user_id=OTHER_OWNER)
    other_runs_event = run_event(1, run_id=OTHER_RUN)
    async with (
        asyncio.timeout(5),
        bus.subscribe(user_id=OWNER, run_id=RUN) as own,
        bus.subscribe(user_id=OTHER_OWNER, run_id=RUN) as other_owner,
        bus.subscribe(user_id=OWNER, run_id=OTHER_RUN) as other_run,
    ):
        for event in (own_event, other_owners_event, other_runs_event):
            bus.publish(event)
        assert await anext(own) == own_event
        assert await anext(other_owner) == other_owners_event
        assert await anext(other_run) == other_runs_event


async def test_blocked_reader_wakes_on_publish_and_context_close() -> None:
    bus = InProcessRunEventBus()
    reading = asyncio.Event()

    async def read(stream: AsyncIterator[RunEvent]) -> RunEvent:
        reading.set()
        return await anext(stream)

    async with asyncio.timeout(5), asyncio.TaskGroup() as readers:
        async with bus.subscribe(user_id=OWNER, run_id=RUN) as stream:
            pending = readers.create_task(read(stream))
            await reading.wait()
            event = run_event(1)
            bus.publish(event)
            assert await pending == event

            async def wait_for_close() -> None:
                with pytest.raises(StopAsyncIteration):
                    await read(stream)

            reading.clear()
            ended = readers.create_task(wait_for_close())
            await reading.wait()
        await ended
    assert bus._subscriptions == {}


async def test_cancelled_consumer_cleans_up_without_affecting_other_readers() -> None:
    bus = InProcessRunEventBus()
    subscribed = asyncio.Event()

    async def detach_on_cancellation() -> None:
        async with bus.subscribe(user_id=OWNER, run_id=RUN) as stream:
            subscribed.set()
            await anext(stream)

    async with (
        asyncio.timeout(5),
        bus.subscribe(user_id=OWNER, run_id=RUN) as active,
        asyncio.TaskGroup() as consumers,
    ):
        detached = consumers.create_task(detach_on_cancellation())
        await subscribed.wait()
        detached.cancel()
        with pytest.raises(asyncio.CancelledError):
            await detached
        assert len(bus._subscriptions[(OWNER, RUN)]) == 1
        event = run_event(1)
        bus.publish(event)
        assert await anext(active) == event
    assert bus._subscriptions == {}


async def test_concurrent_publishers_preserve_order_for_all_readers() -> None:
    bus = InProcessRunEventBus()
    barrier = asyncio.Barrier(2)
    published: list[RunEvent] = []

    async def publish_deltas(text: str) -> None:
        for _ in range(10):
            await barrier.wait()
            event = run_event(len(published) + 1, payload=TextDelta(text=text))
            published.append(event)
            bus.publish(event)

    async with (
        asyncio.timeout(5),
        bus.subscribe(user_id=OWNER, run_id=RUN) as first,
        bus.subscribe(user_id=OWNER, run_id=RUN) as second,
    ):
        async with asyncio.TaskGroup() as publishers:
            publishers.create_task(publish_deltas("a"))
            publishers.create_task(publish_deltas("b"))
        assert len(published) == 20
        assert [await anext(first) for _ in published] == published
        assert [await anext(second) for _ in published] == published


async def test_foreign_event_loop_cannot_publish_subscribe_or_read() -> None:
    bus = InProcessRunEventBus()

    async def use_bus_on_foreign_loop(stream: AsyncIterator[RunEvent]) -> None:
        with pytest.raises(RuntimeError, match="different event loop"):
            bus.publish(run_event(1))
        with pytest.raises(RuntimeError, match="different event loop"):
            async with bus.subscribe(user_id=OWNER, run_id=RUN):
                pytest.fail("Subscription was registered on the foreign loop")
        with pytest.raises(RuntimeError, match="different event loop"):
            await anext(stream)

    async with asyncio.timeout(5), bus.subscribe(user_id=OWNER, run_id=RUN) as stream:
        event = run_event(1, payload=Started())
        bus.publish(event)
        await asyncio.to_thread(asyncio.run, use_bus_on_foreign_loop(stream))
        assert await anext(stream) == event
