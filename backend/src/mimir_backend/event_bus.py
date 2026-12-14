"""Owner-scoped, in-process delivery of typed live run events."""

import asyncio
from collections.abc import AsyncIterator
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from dataclasses import dataclass, field
from typing import Protocol, Self
from uuid import UUID
from weakref import WeakValueDictionary

from mimir_backend.inference import InferenceEvent

_SUBSCRIBER_BUFFER_SIZE = 256
type _Channel = tuple[UUID, UUID]


@dataclass(frozen=True, slots=True)
class RunEvent:
    """An internal event tagged with the trusted producer's run ownership."""

    user_id: UUID
    job_id: UUID | None
    correlation_id: UUID
    event: InferenceEvent
    checkpoint_sequence: int | None = None
    final_text: str | None = field(default=None, repr=False)


class SubscriptionOverflow(Exception):
    """This subscription has lost live events and cannot continue."""


class RunEventPublisher(Protocol):
    def publish(self, event: RunEvent) -> None:
        """Offer one event without waiting for subscribers."""
        ...


class RunEventSubscription(Protocol):
    """A bounded subscription whose closure is observable outside iteration."""

    @property
    def closed(self) -> bool: ...

    async def wait_closed(self) -> None: ...

    def __aiter__(self) -> Self: ...

    async def __anext__(self) -> RunEvent: ...


class RunEventSubscriber(Protocol):
    def subscribe(
        self, *, user_id: UUID, run_id: UUID
    ) -> AbstractAsyncContextManager[RunEventSubscription]:
        """Register on context entry with a user ID supplied by trusted code."""
        ...


class CommittedRunEventPublisher(RunEventPublisher, Protocol):
    """Keep publication in commit order for writers on the same run."""

    def write(
        self, *, user_id: UUID, run_id: UUID
    ) -> AbstractAsyncContextManager[None]:
        """Serialize durable live transitions and publication for this run."""
        ...

    def disconnect(self, *, user_id: UUID, run_id: UUID) -> None:
        """Force a fresh snapshot when commit or publication is uncertain."""
        ...


class _Subscription:
    def __init__(self, loop: asyncio.AbstractEventLoop) -> None:
        self._loop = loop
        self._queue: asyncio.Queue[RunEvent] = asyncio.Queue(_SUBSCRIBER_BUFFER_SIZE)
        self._closed = asyncio.Event()
        self._overflowed = False

    def offer(self, event: RunEvent) -> bool:
        try:
            self._queue.put_nowait(event)
        except asyncio.QueueFull:
            self._overflowed = True
            self.close()
            return False
        return True

    def close(self) -> None:
        self._queue.shutdown(immediate=True)
        self._closed.set()

    @property
    def closed(self) -> bool:
        return self._closed.is_set()

    async def wait_closed(self) -> None:
        self._check_loop()
        await self._closed.wait()

    def __aiter__(self) -> Self:
        return self

    async def __anext__(self) -> RunEvent:
        self._check_loop()
        try:
            event = await self._queue.get()
        except asyncio.QueueShutDown:
            if self._overflowed:
                raise SubscriptionOverflow from None
            raise StopAsyncIteration from None
        self._queue.task_done()
        return event

    def _check_loop(self) -> None:
        if asyncio.get_running_loop() is not self._loop:
            raise RuntimeError("Subscription belongs to a different event loop")


class InProcessRunEventBus:
    """Deliver in publication order on the event loop that created the bus.

    Producers supply authoritative ownership and event order. Consumers supply
    an authenticated owner and an authorized run. Each attachment starts empty.
    """

    def __init__(self) -> None:
        self._loop = asyncio.get_running_loop()
        self._subscriptions: dict[_Channel, set[_Subscription]] = {}
        self._writers: WeakValueDictionary[_Channel, asyncio.Lock] = (
            WeakValueDictionary()
        )

    @asynccontextmanager
    async def write(self, *, user_id: UUID, run_id: UUID) -> AsyncIterator[None]:
        self._check_loop()
        channel = (user_id, run_id)
        lock = self._writers.get(channel)
        if lock is None:
            lock = asyncio.Lock()
            self._writers[channel] = lock
        async with lock:
            yield

    def disconnect(self, *, user_id: UUID, run_id: UUID) -> None:
        self._check_loop()
        for subscription in self._subscriptions.pop((user_id, run_id), ()):
            subscription.close()

    def publish(self, event: RunEvent) -> None:
        self._check_loop()
        channel = (event.user_id, event.event.run_id)
        subscriptions = self._subscriptions.get(channel)
        if subscriptions is None:
            return
        for subscription in tuple(subscriptions):
            if not subscription.offer(event):
                subscriptions.remove(subscription)
        if not subscriptions:
            del self._subscriptions[channel]

    @asynccontextmanager
    async def subscribe(
        self, *, user_id: UUID, run_id: UUID
    ) -> AsyncIterator[RunEventSubscription]:
        self._check_loop()
        channel = (user_id, run_id)
        subscription = _Subscription(self._loop)
        self._subscriptions.setdefault(channel, set()).add(subscription)
        try:
            yield subscription
        finally:
            subscription.close()
            subscriptions = self._subscriptions.get(channel)
            if subscriptions is not None:
                subscriptions.discard(subscription)
                if not subscriptions:
                    del self._subscriptions[channel]

    def _check_loop(self) -> None:
        if asyncio.get_running_loop() is not self._loop:
            raise RuntimeError("Event bus belongs to a different event loop")
