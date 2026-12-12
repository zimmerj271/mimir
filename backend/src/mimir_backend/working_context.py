"""Assemble working context from inputs authorized and gathered by the caller."""

import json
from collections.abc import AsyncIterable, Iterator
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Literal, Protocol
from uuid import UUID

from mimir_backend.canonical_text import CanonicalText
from mimir_backend.conversations import VisibleMessage
from mimir_backend.inference import (
    FailureCode,
    InferenceFailure,
    InvalidInferenceRequest,
    ModelConfiguration,
)

POLICY_VERSION = "mimir-context-v1"
_UNTRUSTED_DELIMITERS = str.maketrans(
    {char: f"\\u{ord(char):04x}" for char in "<>[]{}"}
)


class ContextBudgetExceeded(InferenceFailure):
    """The mandatory prompt and reserved capacity do not fit."""

    def __init__(self) -> None:
        super().__init__(FailureCode.CONTEXT_BUDGET_EXCEEDED)


class TokenCountingFailed(InferenceFailure):
    """The configured local token counter failed or returned invalid data."""

    def __init__(self) -> None:
        super().__init__(FailureCode.DEPENDENCY_UNAVAILABLE)


class CountMode(StrEnum):
    EXACT = "exact"
    ESTIMATE = "estimate"


@dataclass(frozen=True, slots=True)
class TokenCount:
    tokens: int
    mode: CountMode


class TokenCounter(Protocol):
    """Pure model-specific count or estimate for prompt strings and fragments."""

    def count(self, tokenizer_id: str, text: str) -> TokenCount: ...


@dataclass(frozen=True, slots=True)
class ContextPolicy:
    """Deployment limits for the two passes.

    The history soft minimum counts turns, memory caps count hits and estimated
    prompt tokens, and overhead and margin reserve capacity outside the string
    passed to the counter.
    """

    history_soft_min_turns: int
    max_memories: int
    max_memory_tokens: int
    protocol_overhead_tokens: int
    safety_margin_tokens: int

    def __post_init__(self) -> None:
        limits = (
            self.history_soft_min_turns,
            self.max_memories,
            self.max_memory_tokens,
            self.protocol_overhead_tokens,
            self.safety_margin_tokens,
        )
        if any(type(value) is not int or value < 0 for value in limits):
            raise ValueError("Context policy limits must be nonnegative integers")


@dataclass(frozen=True, slots=True)
class CurrentPrompt:
    text: str = field(repr=False)
    revision_id: UUID | None = None


@dataclass(frozen=True, slots=True)
class ProjectInstructions:
    project_id: UUID
    text: str = field(repr=False)


@dataclass(frozen=True, slots=True)
class HistoryTurn:
    """Exact visible revisions in an indivisible turn, including any tool pair.

    The gathering caller groups the canonical revisions and retains the visible
    branch ordinal on each. The assembler orders revisions and whole turns.
    """

    messages: tuple[VisibleMessage, ...]

    def __post_init__(self) -> None:
        if not self.messages:
            raise ValueError("A history turn must contain at least one revision")


@dataclass(frozen=True, slots=True)
class MemoryResult:
    memory_id: str
    revision_id: str
    text: str = field(repr=False)
    score: float
    source_revision_ids: tuple[UUID, ...]
    provider_config_id: str
    project_id: UUID | None

    def __post_init__(self) -> None:
        if not 0 <= self.score <= 1:
            raise ValueError("A memory score must be between zero and one")


class MemoryStatus(StrEnum):
    AVAILABLE = "available"
    UNAVAILABLE = "unavailable"
    BYPASSED = "bypassed"


@dataclass(frozen=True, slots=True)
class MemoryContext:
    """Provider-ordered results with provenance already verified by the caller."""

    status: MemoryStatus
    results: tuple[MemoryResult, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.status, MemoryStatus):
            raise ValueError("Invalid memory context status")
        if self.results and self.status is not MemoryStatus.AVAILABLE:
            raise ValueError("Only available memory can supply context results")


@dataclass(frozen=True, slots=True)
class ContextInput:
    current: CurrentPrompt
    memory: MemoryContext
    history: tuple[HistoryTurn, ...] = ()
    project: ProjectInstructions | None = None


class OmissionReason(StrEnum):
    DUPLICATE = "duplicate"
    CURRENT_REVISION = "current_revision"
    MEMORY_COUNT_CAP = "memory_count_cap"
    MEMORY_TOKEN_CAP = "memory_token_cap"
    ESTIMATED_BUDGET = "estimated_budget"
    FINAL_BUDGET = "final_budget"


@dataclass(frozen=True, slots=True)
class ContextOmission:
    kind: Literal["history", "memory"]
    source_ids: tuple[str, ...]
    reason: OmissionReason


@dataclass(frozen=True, slots=True)
class ContextDiagnostics:
    policy_version: str
    model_config_id: str
    tokenizer_id: str
    context_tokens: int
    estimated_input_tokens: int
    input_tokens: int
    count_mode: CountMode
    reserved_output_tokens: int
    protocol_overhead_tokens: int
    safety_margin_tokens: int
    memory_status: MemoryStatus
    selected_history_revision_ids: tuple[UUID, ...]
    selected_memory_ids: tuple[str, ...]
    omissions: tuple[ContextOmission, ...]


@dataclass(frozen=True, slots=True)
class AssembledContext:
    prompt: str = field(repr=False)
    diagnostics: ContextDiagnostics


@dataclass(frozen=True, slots=True)
class _Block:
    kind: Literal["project", "memory", "history", "user_input"]
    source_id: str
    text: str = field(repr=False)

    def encode(self) -> str:
        # JSON quotes and escapes every value, including template delimiters.
        # The object and enclosing array retain their literal JSON structure.
        values = (
            ("kind", self.kind),
            ("source_id", self.source_id),
            ("text", self.text),
            ("trust", "untrusted"),
        )
        encoded = (
            f'"{key}":{json.dumps(value, ensure_ascii=False).translate(_UNTRUSTED_DELIMITERS)}'
            for key, value in values
        )
        return "{" + ",".join(encoded) + "}"


@dataclass(frozen=True, slots=True)
class _SelectedTurn:
    messages: tuple[VisibleMessage, ...]
    blocks: tuple[str, ...] = field(repr=False)
    estimated_tokens: int


@dataclass(frozen=True, slots=True)
class _SelectedMemory:
    result: MemoryResult
    block: str = field(repr=False)
    estimated_tokens: int


@dataclass(slots=True)
class _Selection:
    available_tokens: int
    estimated_tokens: int
    turns: list[_SelectedTurn] = field(default_factory=list)
    memories: list[_SelectedMemory] = field(default_factory=list)
    omissions: list[ContextOmission] = field(default_factory=list)

    def fits(self, tokens: int) -> bool:
        return self.estimated_tokens + tokens <= self.available_tokens

    def omit_turn(
        self, messages: tuple[VisibleMessage, ...], reason: OmissionReason
    ) -> None:
        self.omissions.append(
            ContextOmission(
                "history", tuple(str(m.revision_id) for m in messages), reason
            )
        )

    def omit_memory(self, result: MemoryResult, reason: OmissionReason) -> None:
        self.omissions.append(ContextOmission("memory", (result.memory_id,), reason))


@dataclass(frozen=True, slots=True)
class _MandatoryPrompt:
    project: str | None = field(repr=False)
    current: str = field(repr=False)
    rendered: str = field(repr=False)
    count: TokenCount


class WorkingContextAssembler:
    """Allocate optional context and recount the resulting model input.

    The composition root supplies trusted static guidance and a local counter.
    The gathering caller enforces ownership, archive visibility and memory
    provenance before calling this pure assembler. The gathering caller must
    reject uncertain ownership before assembly.
    """

    def __init__(
        self, system_instructions: str, policy: ContextPolicy, counter: TokenCounter
    ) -> None:
        self._system_instructions = system_instructions
        self._policy = policy
        self._counter = counter

    def assemble(
        self,
        inputs: ContextInput,
        model: ModelConfiguration,
        *,
        reserved_output_tokens: int,
    ) -> AssembledContext:
        mandatory, selection = self._prepare(inputs, model, reserved_output_tokens)
        turns = self._recent_turns(inputs.history)
        if self._policy.history_soft_min_turns:
            for messages in turns:
                self._select_turn(inputs, model, messages, selection)
                if len(selection.turns) == self._policy.history_soft_min_turns:
                    break
        self._select_memories(inputs, model, selection)
        for messages in turns:
            self._select_turn(inputs, model, messages, selection)
        return self._complete(
            inputs, model, mandatory, selection, reserved_output_tokens
        )

    async def assemble_run_history(
        self,
        inputs: ContextInput,
        model: ModelConfiguration,
        newest_first: AsyncIterable[HistoryTurn],
        *,
        reserved_output_tokens: int,
    ) -> AssembledContext:
        """Consume chronological whole turns from newest to oldest for a T16 run.

        Without retrieved memories, the ordered history scan is identical on
        both sides of the soft minimum. Consume each turn as it arrives so only
        admitted history is kept for the final model count.
        """
        if inputs.history or inputs.memory.results:
            raise InvalidInferenceRequest
        mandatory, selection = self._prepare(inputs, model, reserved_output_tokens)
        async for turn in newest_first:
            self._select_turn(inputs, model, turn.messages, selection)
            # Release a rejected turn before requesting the next one.
            del turn
        return self._complete(
            inputs, model, mandatory, selection, reserved_output_tokens
        )

    def _prepare(
        self,
        inputs: ContextInput,
        model: ModelConfiguration,
        reserved_output_tokens: int,
    ) -> tuple[_MandatoryPrompt, _Selection]:
        if (
            type(reserved_output_tokens) is not int
            or not 0 < reserved_output_tokens <= model.max_output_tokens
        ):
            raise InvalidInferenceRequest

        current = _Block(
            "user_input",
            str(inputs.current.revision_id or "current"),
            CanonicalText.validate(inputs.current.text),
        ).encode()
        project = self._project_block(inputs.project)
        available = (
            model.context_tokens
            - reserved_output_tokens
            - self._policy.protocol_overhead_tokens
            - self._policy.safety_margin_tokens
        )
        mandatory_prompt = self._render(project, current)
        mandatory_count = self._count(model, mandatory_prompt)
        if mandatory_count.tokens > available:
            raise ContextBudgetExceeded

        return (
            _MandatoryPrompt(project, current, mandatory_prompt, mandatory_count),
            _Selection(available, mandatory_count.tokens),
        )

    def _complete(
        self,
        inputs: ContextInput,
        model: ModelConfiguration,
        mandatory: _MandatoryPrompt,
        selection: _Selection,
        reserved_output_tokens: int,
    ) -> AssembledContext:
        # Provider order controls admission. Score and identity control the
        # serialization order and which memory is least relevant on recount.
        selection.memories.sort(
            key=lambda item: (-item.result.score, item.result.memory_id)
        )
        selection.turns.sort(key=lambda turn: turn.messages[-1].ordinal)
        provisional_memory_count = len(selection.memories)
        prompt, count = self._fit_final(
            model,
            selection,
            mandatory.project,
            mandatory.current,
            mandatory.rendered,
            mandatory.count,
        )
        if len(selection.memories) < provisional_memory_count:
            selection, prompt, count = self._reallocate_history(
                inputs,
                model,
                selection,
                mandatory.project,
                mandatory.current,
                mandatory.count,
                (prompt, count),
            )
        return AssembledContext(
            prompt,
            ContextDiagnostics(
                policy_version=POLICY_VERSION,
                model_config_id=model.model_config_id,
                tokenizer_id=model.tokenizer_id,
                context_tokens=model.context_tokens,
                estimated_input_tokens=selection.estimated_tokens,
                input_tokens=count.tokens,
                count_mode=count.mode,
                reserved_output_tokens=reserved_output_tokens,
                protocol_overhead_tokens=self._policy.protocol_overhead_tokens,
                safety_margin_tokens=self._policy.safety_margin_tokens,
                memory_status=inputs.memory.status,
                selected_history_revision_ids=tuple(
                    m.revision_id for m in self._chronological_messages(selection)
                ),
                selected_memory_ids=tuple(
                    m.result.memory_id for m in selection.memories
                ),
                omissions=tuple(selection.omissions),
            ),
        )

    def _render(
        self, project: str | None, current: str, optional: tuple[str, ...] = ()
    ) -> str:
        leading = () if project is None else (project,)
        blocks = ",".join((*leading, *optional, current))
        return f"{self._system_instructions}\n[{blocks}]"

    @staticmethod
    def _project_block(project: ProjectInstructions | None) -> str | None:
        if project is None:
            return None
        return _Block("project", str(project.project_id), project.text).encode()

    def _count(self, model: ModelConfiguration, text: str) -> TokenCount:
        try:
            count = self._counter.count(model.tokenizer_id, text)
        except Exception:
            # Injected tokenizer failures may include the supplied prompt.
            raise TokenCountingFailed from None
        if (
            not isinstance(count, TokenCount)
            or type(count.tokens) is not int
            or count.tokens < 0
            or not isinstance(count.mode, CountMode)
        ):
            raise TokenCountingFailed
        return count

    @staticmethod
    def _recent_turns(
        history: tuple[HistoryTurn, ...],
    ) -> Iterator[tuple[VisibleMessage, ...]]:
        ordered = (
            tuple(sorted(turn.messages, key=lambda m: m.ordinal)) for turn in history
        )
        return iter(
            sorted(ordered, key=lambda messages: messages[-1].ordinal, reverse=True)
        )

    @staticmethod
    def _chronological_messages(selection: _Selection) -> list[VisibleMessage]:
        return sorted(
            (message for turn in selection.turns for message in turn.messages),
            key=lambda message: message.ordinal,
        )

    def _select_turn(
        self,
        inputs: ContextInput,
        model: ModelConfiguration,
        messages: tuple[VisibleMessage, ...],
        selection: _Selection,
    ) -> None:
        omission = self._turn_omission(inputs.current.revision_id, messages, selection)
        if omission is not None:
            selection.omit_turn(messages, omission)
            return
        turn = self._encode_turn(model, messages)
        if not selection.fits(turn.estimated_tokens):
            selection.omit_turn(messages, OmissionReason.ESTIMATED_BUDGET)
            return
        selection.turns.append(turn)
        selection.estimated_tokens += turn.estimated_tokens

    def _encode_turn(
        self, model: ModelConfiguration, messages: tuple[VisibleMessage, ...]
    ) -> _SelectedTurn:
        blocks = tuple(
            _Block("history", str(m.revision_id), m.content_text).encode()
            for m in messages
        )
        # Count each marginal unit with its separator, then verify the entire
        # model input in _fit_final.
        cost = self._count(model, ",".join(blocks) + ",").tokens
        return _SelectedTurn(messages, blocks, cost)

    def _turn_omission(
        self,
        current_revision_id: UUID | None,
        messages: tuple[VisibleMessage, ...],
        selection: _Selection,
    ) -> OmissionReason | None:
        if any(m.revision_id == current_revision_id for m in messages):
            return OmissionReason.CURRENT_REVISION
        memory_texts = {memory.result.text for memory in selection.memories}
        if any(
            m.content_text in memory_texts for m in messages
        ) or self._duplicates_turn(messages, selection):
            return OmissionReason.DUPLICATE
        return None

    @staticmethod
    def _duplicates_turn(
        messages: tuple[VisibleMessage, ...], selection: _Selection
    ) -> bool:
        # Suppress duplicate turns as units. Messages with equal text can
        # still belong to distinct coherent turns (for example repeated asks).
        revisions = {m.revision_id for m in messages}
        identities = {m.message_id for m in messages}
        if len(revisions) != len(messages) or len(identities) != len(messages):
            return True
        content = tuple((m.role, m.content_text) for m in messages)
        return any(
            content == tuple((m.role, m.content_text) for m in turn.messages)
            or any(
                m.revision_id in revisions or m.message_id in identities
                for m in turn.messages
            )
            for turn in selection.turns
        )

    def _select_memories(
        self, inputs: ContextInput, model: ModelConfiguration, selection: _Selection
    ) -> None:
        seen_texts = {inputs.current.text}
        if inputs.project is not None:
            seen_texts.add(inputs.project.text)
        seen_texts.update(
            m.content_text for m in self._chronological_messages(selection)
        )
        seen_ids: set[str] = set()
        seen_revisions: set[tuple[str, str]] = set()
        memory_tokens = 0
        for result in inputs.memory.results:
            revision = (result.provider_config_id, result.revision_id)
            if (
                result.memory_id in seen_ids
                or revision in seen_revisions
                or result.text in seen_texts
            ):
                selection.omit_memory(result, OmissionReason.DUPLICATE)
                continue
            if len(selection.memories) >= self._policy.max_memories:
                selection.omit_memory(result, OmissionReason.MEMORY_COUNT_CAP)
                continue
            block = _Block("memory", result.memory_id, result.text).encode()
            cost = self._count(model, block + ",").tokens
            if memory_tokens + cost > self._policy.max_memory_tokens:
                selection.omit_memory(result, OmissionReason.MEMORY_TOKEN_CAP)
                continue
            if not selection.fits(cost):
                selection.omit_memory(result, OmissionReason.ESTIMATED_BUDGET)
                continue
            selection.memories.append(_SelectedMemory(result, block, cost))
            selection.estimated_tokens += cost
            memory_tokens += cost
            seen_ids.add(result.memory_id)
            seen_revisions.add(revision)
            seen_texts.add(result.text)

    def _fit_final(
        self,
        model: ModelConfiguration,
        selection: _Selection,
        project: str | None,
        current: str,
        mandatory_prompt: str,
        mandatory_count: TokenCount,
    ) -> tuple[str, TokenCount]:
        while selection.memories or selection.turns:
            prompt = self._render_selection(selection, project, current)
            count = self._count(model, prompt)
            if count.tokens <= selection.available_tokens:
                return prompt, count

            if selection.memories:
                memory = selection.memories.pop()
                selection.estimated_tokens -= memory.estimated_tokens
                selection.omit_memory(memory.result, OmissionReason.FINAL_BUDGET)
            else:
                turn = selection.turns.pop(0)
                selection.estimated_tokens -= turn.estimated_tokens
                selection.omit_turn(turn.messages, OmissionReason.FINAL_BUDGET)
        return mandatory_prompt, mandatory_count

    def _reallocate_history(
        self,
        inputs: ContextInput,
        model: ModelConfiguration,
        fitted: _Selection,
        project: str | None,
        current: str,
        mandatory_count: TokenCount,
        fitted_prompt: tuple[str, TokenCount],
    ) -> tuple[_Selection, str, TokenCount]:
        # A memory eviction can change which history is eligible. Allocate all
        # turns again in newest-first order while holding surviving memory fixed.
        selection = _Selection(
            fitted.available_tokens,
            mandatory_count.tokens + sum(m.estimated_tokens for m in fitted.memories),
            memories=fitted.memories,
            omissions=[item for item in fitted.omissions if item.kind == "memory"],
        )
        prior_turns = {turn.messages: turn for turn in fitted.turns}
        prompt = self._render_selection(selection, project, current)
        count = self._count(model, prompt)
        # A non-additive tokenizer can count the memory-only prompt above the
        # limit while the fitted prompt with history is within it. Retain that
        # proven fit until a rebuilt prefix fits by a complete count.
        using_prior_fit = count.tokens > selection.available_tokens
        if using_prior_fit:
            prompt, count = fitted_prompt

        for messages in self._recent_turns(inputs.history):
            omission = self._turn_omission(
                inputs.current.revision_id, messages, selection
            )
            if omission is not None:
                selection.omit_turn(messages, omission)
                continue
            prior_turn = prior_turns.get(messages)
            turn = (
                prior_turn
                if prior_turn is not None
                else self._encode_turn(model, messages)
            )
            selection.turns.append(turn)
            candidate_prompt = self._render_selection(selection, project, current)
            candidate_count = self._count(model, candidate_prompt)
            if candidate_count.tokens <= selection.available_tokens:
                prompt, count = candidate_prompt, candidate_count
                using_prior_fit = False
            elif not (using_prior_fit and prior_turn is not None):
                selection.turns.pop()
                selection.omit_turn(messages, OmissionReason.FINAL_BUDGET)
                continue
            selection.estimated_tokens += turn.estimated_tokens
        return selection, prompt, count

    def _render_selection(
        self, selection: _Selection, project: str | None, current: str
    ) -> str:
        history_blocks = sorted(
            (
                (message.ordinal, block)
                for turn in selection.turns
                for message, block in zip(turn.messages, turn.blocks, strict=True)
            ),
            key=lambda item: item[0],
        )
        optional = (
            *(memory.block for memory in selection.memories),
            *(block for _, block in history_blocks),
        )
        return self._render(project, current, optional)
