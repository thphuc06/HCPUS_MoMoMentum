"""Một lượt hội thoại: mã điều khiển thứ tự + tự phát event AG-UI ("Cách B" của docs/research/strands-agui.md).

Vì sao không dùng `StrandsAgent` của `ag-ui-strands` (Cách A): router, đường nhanh một tool, khối UI, đường suy giảm và `turn_blocks` đều nằm *ngoài*
vòng lặp của một Agent, và cần giữ đúng thứ tự event (khối UI trước `TOOL_CALL_RESULT`, luôn kết thúc bằng `RUN_FINISHED`, không bao giờ luồng rỗng).
Strands vẫn được dùng cho `MCPClient` (tool), `Agent` viết câu trả lời, và `Model` đo đếm (`MeteredModel`).

Luồng (mã điều khiển, không để LLM quyết định thứ tự):

    RUN_STARTED
      -> L0: che PII (yofina_core.pii) -> danh sách hũ cho router: mục `yofina.wallet` frontend gửi trong `context` của lượt, không có
         thì đọc ví một lần IM LẶNG (get_jar_balances, dùng lại cho cả lượt; thẻ tool phát khi lượt dùng kết quả) -> router (model nhỏ,
         ép tool, nhận danh sách hũ của ví để chọn hũ chi và ngày mô phỏng để đổi hạn ra ngày) song song với Guardrail đầu vào
         (router lỗi: bộ phân loại dự phòng bằng luật; Guardrail chặn: coi như ngoài phạm vi)
      -> số tiền bằng ngoại tệ: knowledge___get_exchange_rate đổi sang VND (amount_vnd lấy từ kết quả tool; fx_chat.py)
      -> thiếu ô bắt buộc (số tiền, cách trả, hũ): khối `clarify` đúng một câu, kết thúc lượt (lượt sau router ghép với câu trước)
      -> ý định:
           lookup (balance|transactions|forecast|obligations)   đường nhanh: một tool + một câu của model nhỏ
           what_if            L2 Orchestrator -> tool song song -> run_scenario -> khối số liệu -> L3 Analyst -> L4 Verifier -> L5 Composer (whatif.py)
           affordability      affordability_check -> khối affordability_card ngay -> model nhỏ viết 2 câu trong thời hạn (quá hạn/lỗi: bỏ phần lời)
           profile_update     update_profile KHÔNG token -> khối confirm_action
           move               get_jar_balances + move_between_jars KHÔNG token -> khối confirm
           out_of_scope       notice + suggestions (không có câu do model viết)
           chitchat           câu của router (đã qua kiểm số và Guardrail) hoặc model nhỏ
      -> khối notice (nếu suy giảm) -> lưu turn_blocks + bản ghi lượt -> RUN_FINISHED

Agent không bao giờ điền cờ xác nhận hay token; đường ghi thật do frontend gọi REST (ADR-0002).
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import time
from collections.abc import AsyncIterator, Awaitable, Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import UTC, date, datetime, timedelta
from typing import Any

from ag_ui.core import BaseEvent, RunAgentInput

from yofina_agent import advisor, behavior_chat, notices, trace
from yofina_agent import events as ev
from yofina_agent import memory as agent_memory
from yofina_agent.clarify import (
    CREDIT_CHIP,
    GOAL_DATE_QUESTION,
    NOTICE_CHIP_LABELS,
    NOTICE_CHIP_PROMPTS,
    PAY_QUESTION,
    ROADMAP_CHOICE_CHIPS,
    InferredJar,
    goal_date_chips,
    goal_jar_question,
    infer_pay_jar,
    is_known_item_update,
    known_item_date_retry_question,
    known_item_question,
    lacks_pay_jar,
    purchase_funding,
    question_kind,
    resolve_clarify,
    roadmap_choice_question,
)
from yofina_agent.compact import (
    compact_affordability,
    compact_confirm,
    compact_confirm_action,
    compact_forecast,
    compact_forecast_overview,
    compact_jars,
    compact_known_item_split,
    compact_obligations,
    compact_resilience,
    compact_roadmap,
    compact_roadmap_funding,
    compact_roadmap_steps,
    compact_stress,
    compact_transactions,
    said_amounts,
)
from yofina_agent.fallback import classify_by_rules
from yofina_agent.fee_citation import on_knowledge
from yofina_agent.fx_chat import convert_foreign_amount, on_exchange_rate
from yofina_agent.guardrail import Guardrail, GuardrailResult
from yofina_agent.identity import Identity
from yofina_agent.ingest_chat import on_ingest
from yofina_agent.jars import JarMatch, resolve_jar
from yofina_agent.roadmap_agent import UserGoal, build_roadmap
from yofina_agent.router import (
    PENDING_INTENTS,
    checked_spend_jar,
    merge_pending,
    pending_params,
    route,
    routed_summary,
    router_jar_list,
    wallet_context,
)
from yofina_agent.schemas import (
    ROUTER_TX_TYPES,
    ClarifyChipIn,
    ClarifyRequest,
    Intent,
    IntentParams,
    IntentResult,
    Verdict,
    date_spec_args,
)
from yofina_agent.settings import AgentSettings
from yofina_agent.store import (
    TurnBlockStore,
    TurnRecordStore,
    UnconfiguredTurnRecordStore,
)
from yofina_agent.textutil import match_shock_id, normalize, parse_amount_vnd, parse_goal_date, resolved_date_facts
from yofina_agent.tools import (
    ContractMismatch,
    GatewayTools,
    ToolKind,
    ToolOutcome,
    affordability_block,
    asks_pay_jar,
    confirm_action_block,
    confirm_block,
    forecast_block,
    jar_summary_block,
    resilience_block,
    roadmap_block,
    stress_block,
)
from yofina_agent.verifier import Allowed, NumericGrounding
from yofina_agent.whatif import AmendedItem, WhatIfState, latest_item, run_what_if
from yofina_agent.writer import (
    MEMORY_TASKS,
    PHASE4_TASKS,
    SAID_AMOUNT_TASKS,
    SAID_AMOUNTS_KEY,
    check_grounding,
    has_ungrounded_numbers,
    write_stream,
)
from yofina_core import blocks as B
from yofina_core import quota as daily_quota
from yofina_core.clock import app_timezone
from yofina_core.dates import DateResolveError, ResolvedDate, add_months, resolve_date
from yofina_core.errors import ErrorCode
from yofina_core.llm import AllModelsFailed, LlmGateway, ModelBudgetExceeded, StructuredOutputError, TurnScope
from yofina_core.money import format_vnd, format_vnd_short
from yofina_core.pii import mask_pii
from yofina_core.resilience import load_shock_set
from yofina_core.roadmap import JobStage, Roadmap, RoadmapReasonCode
from yofina_core.suitability import SuitabilityVerdict
from yofina_core.wallet import is_buffer_jar, is_goal_jar

log = logging.getLogger("yofina.agent.turn")

_DONE = object()

#: Ghi lượt chạy nền sau `RUN_FINISHED` (#11). Giữ tham chiếu để tác vụ không bị thu gom và để `/ping` báo bận.
_PERSISTING: set[asyncio.Task[None]] = set()


def background_busy() -> bool:
    """True khi còn việc nền sau `RUN_FINISHED` (ghi lượt, ghi bộ nhớ): `/ping` trả `HealthyBusy` để Runtime giữ phiên."""
    return any(not t.done() for t in _PERSISTING) or agent_memory.busy()


async def drain_background() -> None:
    """Chờ mọi việc nền xong (test, và khi tắt tiến trình). Như `memory.drain`: chỉ chờ tác vụ chưa xong của vòng lặp hiện tại."""
    loop = asyncio.get_running_loop()
    while pending := [t for t in _PERSISTING if not t.done() and t.get_loop() is loop]:
        await asyncio.gather(*pending, return_exceptions=True)
    await agent_memory.drain()

#: lỗi tạm thời của tool đáng thử lại một lần (lỗi nghiệp vụ như hết tiền, từ chối quyền thì không)
_TRANSIENT_CODES = {
    ErrorCode.DATABASE_UNAVAILABLE.value,
    ErrorCode.INTERNAL_ERROR.value,
    ErrorCode.RATE_LIMITED.value,
}
#: Lỗi nghiệp vụ của tool phase 4 (điểm, cú sốc) thực chất là trạng thái trống: khối `notice` kind `info`, không phải `error`.
_EMPTY_STATE_CODES = frozenset(
    {ErrorCode.PROFILE_INCOMPLETE.value, ErrorCode.FORECAST_UNAVAILABLE.value}
)
#: Lộ trình: chỉ chưa khai lương là trạng thái trống; FORECAST_UNAVAILABLE ở đây là lỗi gọi bộ tối ưu (forecast_client).
_ROADMAP_EMPTY_CODES = frozenset({ErrorCode.PROFILE_INCOMPLETE.value})
_DEGRADED_REASON = {
    ErrorCode.MODEL_BUDGET_EXCEEDED.value: "model_budget",
    ErrorCode.RATE_LIMITED.value: "model_error",
    ErrorCode.INTERNAL_ERROR.value: "model_error",
    "NUMERIC_UNVERIFIED": "verifier_failed",
}


@dataclass
class TurnDeps:
    """Thứ lượt hội thoại cần; test thay `tools_factory`/`llm`/`store`, mã sản phẩm dùng giá trị thật."""

    settings: AgentSettings
    llm: Callable[[], LlmGateway]  # tạo lười: đọc cấu hình/SSM sau khi đã phát RUN_STARTED
    store: TurnBlockStore
    tools_factory: Callable[[Identity], GatewayTools]
    now: Callable[[], datetime] = lambda: datetime.now(UTC)
    guardrail: Guardrail | None = None  # None: không lọc (test hoặc chưa cấu hình)
    records: TurnRecordStore = field(default_factory=UnconfiguredTurnRecordStore)
    memory: agent_memory.AgentMemory | None = None  # None: cấu hình từ môi trường (`YOFINA_MEMORY_ID`; vắng thì tắt)
    # None: trần lượt chat của tiến trình (`daily_quota.shared`, bảng `YOFINA_USAGE_TABLE`; vắng thì tắt), tạo lười
    quota: daily_quota.AccountQuota | None = None


@dataclass
class CallResult:
    outcome: ToolOutcome
    compact: dict[str, Any] | None
    blocks: list[Any] = field(default_factory=list)
    #: lần gọi im lặng (`call_tool(quiet=True)`): các event TOOL_CALL_* chưa phát, phát khi phần sau của lượt dùng kết quả
    deferred: list[BaseEvent] | None = None

    @property
    def block(self) -> Any:
        return self.blocks[0] if self.blocks else None


def _jar_rows(payload: Mapping[str, Any]) -> list[dict[str, Any]]:
    return [dict(j) for j in payload["data"]["jars"]]


class Turn:
    def __init__(
        self,
        deps: TurnDeps,
        run_input: RunAgentInput,
        identity: Identity,
        *,
        trace_id: str,
        conversation_id: str,
    ) -> None:
        self.d, self.s = deps, deps.settings
        self.run_input, self.identity = run_input, identity
        self.trace_id, self.conversation_id = trace_id, conversation_id
        self.queue: asyncio.Queue[Any] = asyncio.Queue()
        self.scope = TurnScope(self.s.max_model_calls_per_turn)
        self.tools = deps.tools_factory(identity)
        self.blocks: dict[str, dict[str, Any]] = {}  # id khối -> dạng dây (giữ thứ tự phát)
        self.user_text = ""
        self.history = ""
        # lời người dùng và dòng "Ứng dụng:" trong cùng cửa sổ lịch sử (không có lời của Yofina): căn cứ cho số trong chữ router tự viết
        self.history_basis: list[str] = []
        self.assistant_parts: list[str] = []  # các tin nhắn chữ đã phát, để lưu cùng lượt
        self.intent: str | None = None
        self.tool_calls = 0
        self.llm_down = False
        self.degrade_code: str | None = None
        self.degrade_noticed = False
        self.app_date: date | None = None
        self._llm: LlmGateway | None = None
        self._jars: CallResult | None = None
        self._jar_rows: list[dict[str, Any]] = []
        self._router_jar_list: list[dict[str, str]] = []  # danh sách hũ đã đưa router ở lượt này (mã, tên, kind, purpose)
        self._client_app_date: date | None = None  # ngày mô phỏng frontend gửi kèm danh sách hũ (chỉ để router đổi hạn ra ngày)
        # hũ trả mã suy từ loại chi khi người dùng không nêu hũ (lượt chỉ đọc), hũ ứng viên ngang nhau khi chưa rõ (chip đứng đầu)
        self.inferred_jar: InferredJar | None = None
        self._jar_candidates: tuple[str, ...] = ()
        self._inferred_noticed = False
        # dấu vết cho bản ghi lượt
        self._t0 = time.perf_counter()
        self.steps: list[trace.TurnStep] = []  # theo thứ tự bắt đầu; mỗi lần gọi tool một bước (call_tool)
        self.tool_log: list[ToolOutcome] = []
        self.compacts: dict[str, dict[str, Any]] = {}
        self.bases: list[Mapping[str, Any]] = []
        self.suitability: list[SuitabilityVerdict] = []
        self.extra_rules: dict[str, B.RuleCheck] = {}
        self.verified: bool | None = None
        self.outcome = "ok"
        self.outcome_code: str | None = None
        self.whatif: WhatIfState | None = None
        self.scenario_listing: Any = None  # kết quả `list_scenarios` của lượt (đọc một lần, `whatif._list_scenarios`)
        self.amended: AmendedItem | None = None  # khoản vừa chạy được đổi số tiền ở lượt này (`inherit_amended_item`)
        self.asked_kinds: frozenset[str] = frozenset()  # loại câu hỏi đã có trong chuỗi chưa hoàn tất của câu này (chốt không hỏi lại)
        self.guardrail_reason: str | None = None
        self.guardrail_input: GuardrailResult | None = None  # kết quả Guardrail đầu vào (bộ nhớ chỉ ghi lượt đã qua)
        self.memory_action: str | None = None  # ý định `memory`: router nói người dùng HỎI hay NÓI (chính sách ghi bộ nhớ dùng)
        self._goal_asked = False  # lộ trình: đã hỏi lại hạn hoặc hũ của mục tiêu ở lượt này
        self._date_from_history = False  # cụm chỉ hạn của mục tiêu chỉ có từ mã đọc lại câu cũ (`goal_deadline`)
        self._goal_before: date | None = None  # mốc khi hạn mục tiêu là ngày liền trước mốc đó (`goal_deadline`, `_before_anchor`)
        self.request_text: str | None = None  # câu yêu cầu gốc khi lượt này trả lời câu hỏi lại (đã che PII)
        self.memory = agent_memory.TurnMemory.for_deps(deps)

    # --- dấu vết ----------------------------------------------------------------------------
    @contextlib.contextmanager
    def step(self, name: str) -> Iterator[None]:
        """Đo một bước; bước giữ chỗ trong `steps` lúc BẮT ĐẦU nên lần gọi tool bên trong (kể cả song song) đứng sau nó."""
        entry = trace.TurnStep(name)
        self.steps.append(entry)
        started = time.perf_counter()
        try:
            yield
        finally:
            entry.ms = int((time.perf_counter() - started) * 1000)

    def note_basis(self, basis: Mapping[str, Any] | None) -> None:
        """Ghi cơ sở của dự báo (độ tin cậy) và phát `notice` độ tin cậy thấp nếu dữ liệu ít hoặc chỉ là ước lượng ban đầu."""
        if not basis:
            return
        self.bases.append(basis)
        if basis["is_initial_estimate"] or int(basis["history_days"]) < self.s.low_data_days:
            t, m = notices.LOW_DATA
            self.emit_notice(
                kind="low_data", code=None, title=t, message=m, degraded_reason="short_history", block_id=f"notice:{self.trace_id}:short_history"
            )
        elif (coverage := basis.get("coverage")) is not None and float(coverage) < self.s.low_coverage_threshold:
            t, m = notices.LOW_COVERAGE
            self.emit_notice(
                kind="low_data", code=None, title=t, message=m, degraded_reason="low_coverage", block_id=f"notice:{self.trace_id}:low_coverage"
            )

    def record_verdict(self, verdict: Verdict, checked: list[tuple[Any, SuitabilityVerdict]]) -> None:
        self.suitability = [v for _, v in checked]
        self.verified = verdict.ok
        self.extra_rules["numeric_grounding"] = B.RuleCheck(
            rule_id="numeric_grounding",
            label="Số liệu có căn cứ",
            outcome="pass" if verdict.grounding.ok else "fail",
            detail=f"Đã kiểm {verdict.grounding.checked_count} con số trong lời giải thích.",
        )

    def compact_of(self, short_name: str) -> dict[str, Any] | None:
        return self.compacts.get(short_name)

    def grounding_payloads(self) -> list[Any]:
        return [o.payload for o in self.tool_log if o.kind is ToolKind.OK and o.payload]

    @property
    def jar_rows(self) -> list[dict[str, Any]]:
        return self._jar_rows

    def jar_names(self, compact: Mapping[str, Any] | None = None) -> list[str] | None:
        """Tên các hũ thật của người dùng đã đọc trong lượt (danh sách hũ của lượt, hoặc `jars` trong bản gọn của tra cứu số dư).
        None khi lượt chưa đọc hũ nào: khối bộ nhớ khi đó không đánh dấu sở thích nói về hũ nào."""
        rows = list(self._jar_rows)
        if compact is not None and isinstance(compact.get("jars"), list):
            rows += [j for j in compact["jars"] if isinstance(j, Mapping)]
        rows += self._router_jar_list  # danh sách hũ frontend gửi (chỉ tên, để đánh dấu sở thích nói về hũ nào)
        names = [str(j["name"]) for j in rows if isinstance(j.get("name"), str) and j["name"]]
        return list(dict.fromkeys(names)) or None

    async def memory_block(self, compact: Mapping[str, Any] | None = None) -> str:
        """Khối `<bo_nho_nguoi_dung>` cho người viết và Analyst: sở thích đánh dấu theo hũ thật của lượt, ngày ghi theo ngày mô phỏng.
        Khối không vào bản gọn nên không bao giờ là căn cứ cho số tiền."""
        return await self.memory.prompt_block(jar_names=self.jar_names(compact), app_date=self.app_date)

    def model_calls_left(self) -> int:
        if self.llm_down:
            return 0
        cap = self.scope.max_calls
        return 10**6 if cap is None else max(cap - self.scope.calls, 0)

    def degrade_if_no_model(self) -> None:
        if self.degrade_code is None:
            self.degrade_code = ErrorCode.MODEL_BUDGET_EXCEEDED.value

    def block_app_date(self) -> date:
        return self.app_date or datetime.now(app_timezone()).date()

    # --- phát event -------------------------------------------------------------------------
    def emit(self, event: BaseEvent) -> None:
        self.queue.put_nowait(event)

    def emit_block(self, block: B._BlockBase) -> None:
        wire = B.block_to_wire(block)
        self.blocks[wire["id"]] = wire
        self.emit(ev.block_snapshot(wire))

    def emit_notice(
        self,
        *,
        kind: B.NoticeKind,
        code: str | None,
        title: str,
        message: str,
        retryable: bool | None = None,
        degraded_reason: str | None = None,
        missing: list[str] | None = None,
        suggestions: list[dict[str, str]] | None = None,
        block_id: str | None = None,
    ) -> None:
        self.emit_block(
            B.build_notice(
                kind=kind,
                title=title,
                message=message,
                trace_id=self.trace_id,
                source_tool="agent",
                as_of=self.d.now(),
                app_date=self.block_app_date(),
                code=code,
                retryable=retryable,
                degraded_reason=degraded_reason,
                missing=missing,
                suggestions=suggestions,
                block_id=block_id,
            )
        )

    async def emit_text(self, chunks: AsyncIterator[str]) -> str:
        """Phát một tin nhắn chữ từ các mẩu; luôn đóng tin nhắn kể cả khi bị lỗi/hủy giữa chừng."""
        mid, started, parts = ev.new_id("msg-"), False, []
        try:
            async for delta in chunks:
                if not started:
                    self.emit(ev.text_start(mid))
                    started = True
                self.emit(ev.text_content(mid, delta))
                parts.append(delta)
        finally:
            if started:
                self.emit(ev.text_end(mid))
            if parts:
                self.assistant_parts.append("".join(parts))
        return "".join(parts)

    async def emit_fixed_text(self, text: str) -> None:
        async def one() -> AsyncIterator[str]:
            yield text

        await self.emit_text(one())

    # --- suy giảm ---------------------------------------------------------------------------
    async def within_quota(self) -> bool:
        """Trần lượt chat của tài khoản (#13): tính một lượt trước mọi lời gọi model, bộ nhớ, tool. Chạm trần thì khối `notice`
        lỗi và trả False (kết thúc lượt). Chạy ngoài event loop: lần đầu tạo client DynamoDB, đọc trần ở SSM; sau đó một
        `UpdateItem`. Bộ đếm lỗi thì `take` tự cho qua."""
        quota = self.d.quota
        try:
            await asyncio.to_thread(
                lambda: (quota or daily_quota.shared(daily_quota.CHAT)).take(self.identity.sub)
            )
        except daily_quota.DailyQuotaExceeded as exc:
            self.emit_notice(
                kind="error",
                code=exc.code.value,
                title=daily_quota.EXCEEDED_TITLE,
                message=exc.message,
                retryable=False,
            )
            return False
        return True

    @property
    def llm(self) -> LlmGateway:
        assert self._llm is not None, "gọi ensure_llm() trước"
        return self._llm

    async def ensure_llm(self) -> None:
        """Nạp cổng model (đọc cấu hình/SSM, tạo client) trong luồng nền để không chặn event loop."""
        if self._llm is None and not self.llm_down:
            try:
                self._llm = await asyncio.to_thread(self.d.llm)
            except Exception as exc:  # thiếu/sai cấu hình model: suy giảm, không sập lượt
                self.llm_failed(exc)
                self.llm_down = True

    def llm_failed(self, exc: BaseException) -> None:
        """Model không gọi được: ghi nhận lý do để cuối lượt hiện một khối `notice`."""
        if isinstance(exc, ModelBudgetExceeded):
            code, down = ErrorCode.MODEL_BUDGET_EXCEEDED, exc.reason != "turn_limit"
        elif isinstance(exc, AllModelsFailed):
            code, down = ErrorCode.RATE_LIMITED, True
        else:
            code, down = ErrorCode.INTERNAL_ERROR, False
        self.llm_down = self.llm_down or down
        self.degrade_code = self.degrade_code or code.value
        log.warning(
            json.dumps(
                {
                    "event": "llm_degraded",
                    "code": code.value,
                    "error": f"{type(exc).__name__}: {exc}"[:300],
                },
                ensure_ascii=False,
            )
        )

    def flush_degraded_notice(self, *, message_override: tuple[str, str] | None = None) -> None:
        if self.degrade_code and not self.degrade_noticed:
            title, message = message_override or notices.DEGRADED.get(
                self.degrade_code, notices.DEGRADED[ErrorCode.INTERNAL_ERROR]
            )
            self.emit_notice(
                kind="degraded",
                code=self.degrade_code,
                title=title,
                message=message,
                degraded_reason=_DEGRADED_REASON.get(self.degrade_code),
                retryable=self.degrade_code != ErrorCode.MODEL_BUDGET_EXCEEDED.value,
            )
            self.degrade_noticed = True

    def tool_failure(
        self,
        outcome: ToolOutcome,
        *,
        retryable: bool | None = None,
        empty_codes: frozenset[str] = frozenset(),
    ) -> None:
        """Lỗi tool -> khối `notice`, dùng đúng thông điệp an toàn của tool. Kind `error`, trừ khi tool trả lỗi nghiệp vụ có mã trong
        `empty_codes` (trạng thái trống như chưa khai lương, chưa có dự báo): kind `info`, vì đó không phải lỗi."""
        code = outcome.code or ErrorCode.INTERNAL_ERROR.value
        self.outcome, self.outcome_code = "error", code
        transient = outcome.kind is ToolKind.UNAVAILABLE or code in _TRANSIENT_CODES
        empty = outcome.kind is ToolKind.TOOL_ERROR and code in empty_codes
        self.emit_notice(
            kind="info" if empty else "error",
            code=code,
            title=notices.ERROR_TITLES.get(code, notices.DEFAULT_ERROR_TITLE),
            message=outcome.message or notices.GENERIC_ERROR_MESSAGE,
            retryable=retryable if retryable is not None else (transient or None),
            degraded_reason="tool_error" if transient else None,
        )

    # --- gọi tool ---------------------------------------------------------------------------
    async def call_tool(
        self,
        short_name: str,
        args: dict[str, Any],
        *,
        compact: Callable[[ToolOutcome], dict[str, Any]] | None = None,
        block: Callable[[ToolOutcome, str], Any] | None = None,
        target: str = "ledger",
        emit: bool = True,
        quiet: bool = False,
    ) -> CallResult:
        """TOOL_CALL_START/ARGS/END -> gọi Gateway -> [ACTIVITY_SNAPSHOT khối] -> TOOL_CALL_RESULT bản gọn.

        Khối UI phát **trước** `TOOL_CALL_RESULT`; model chỉ thấy bản gọn. `block` trả một khối hoặc danh sách khối. `emit=False`: dựng khối
        nhưng chưa phát (người gọi tự phát, ví dụ khối xác nhận đi sau khối `options`). `quiet=True`: lần gọi vẫn là một tool call thật
        (đếm trần, bản ghi lượt) nhưng các event TOOL_CALL_* (thẻ tool trên UI) chưa phát mà giữ ở `CallResult.deferred`, phát khi phần
        sau của lượt dùng kết quả (`announce`); khối không phát.
        """
        name = self.s.tool(short_name, target=target)
        tcid = ev.new_id("tc-")
        deferred: list[BaseEvent] | None = [] if quiet else None
        out = deferred.append if deferred is not None else self.emit
        out(ev.tool_call_start(tcid, name))
        if args:
            out(ev.tool_call_args(tcid, args))
        out(ev.tool_call_end(tcid))

        self.tool_calls += 1
        # một bước của bản ghi lượt cho MỖI lần gọi (giữ chỗ lúc bắt đầu, nên lượt song song vẫn theo thứ tự gọi); chỉ tên, thời lượng,
        # trạng thái, mã lỗi: không tham số, không kết quả
        tstep = trace.TurnStep(trace.tool_step_name(target, short_name))
        self.steps.append(tstep)
        started = time.perf_counter()
        if self.tool_calls > self.s.max_tool_calls_per_turn:
            outcome = ToolOutcome(
                name,
                ToolKind.UNAVAILABLE,
                code=ErrorCode.RATE_LIMITED.value,
                message=notices.GENERIC_ERROR_MESSAGE,
                detail="vượt trần số tool call mỗi lượt",
            )
        else:
            finished = False
            try:
                outcome = await self.tools.call(name, args)
                finished = True
            finally:
                tstep.ms = int((time.perf_counter() - started) * 1000)
                if not finished:  # bị hủy/hết giờ/lỗi bất ngờ giữa chừng: vẫn đóng tool call cho hợp lệ
                    tstep.status, tstep.code = "error", ErrorCode.INTERNAL_ERROR.value
                    interrupted = {
                        "status": "ERROR",
                        "code": ErrorCode.INTERNAL_ERROR.value,
                        "message": notices.GENERIC_ERROR_MESSAGE,
                    }
                    if deferred is None:  # lần gọi im lặng bị ngắt: chưa phát gì nên không có gì để đóng
                        self.emit(ev.tool_call_result(tcid, interrupted))

        built: list[Any] = []
        compact_view: dict[str, Any] | None = None
        if outcome.ok:
            try:
                if block is not None:
                    made = block(outcome, self.trace_id)
                    built = list(made) if isinstance(made, (list, tuple)) else [made]
                if compact is not None:
                    compact_view = compact(outcome)
            except (ContractMismatch, KeyError, ValueError) as exc:
                outcome = ToolOutcome(
                    name,
                    ToolKind.BAD_RESULT,
                    code=ErrorCode.INTERNAL_ERROR.value,
                    message=notices.GENERIC_ERROR_MESSAGE,
                    detail=str(exc)[:300],
                    args=args,
                )
                built, compact_view = [], None
        tstep.status, tstep.code = trace.tool_status(outcome)  # sau khi dựng khối: kết quả sai hợp đồng là `error`
        if outcome.payload and isinstance(outcome.payload.get("app_date"), str):
            with contextlib.suppress(ValueError):
                self.app_date = date.fromisoformat(outcome.payload["app_date"])
        self.tool_log.append(outcome)
        if compact_view is not None:
            self.compacts[short_name] = compact_view
        if emit and deferred is None:
            for b in built:
                self.emit_block(b)
        if outcome.ok:
            result_view = (
                compact_view if compact_view is not None else {"status": outcome.payload["status"]}
            )
        else:
            result_view = {"status": "ERROR", "code": outcome.code, "message": outcome.message}
        out(ev.tool_call_result(tcid, result_view))
        return CallResult(outcome, compact_view, built, deferred)

    async def call_tool_retry(
        self, short_name: str, args: dict[str, Any], *, retry: bool = True, **kw: Any
    ) -> CallResult:
        """`call_tool`, thử lại tối đa `tool_retry_attempts` lần khi lỗi tạm thời (hết giờ, dịch vụ chưa sẵn sàng)."""
        res = await self.call_tool(short_name, args, **kw)
        if not retry:
            return res
        for _ in range(self.s.tool_retry_attempts):
            o = res.outcome
            transient = o.kind is ToolKind.UNAVAILABLE or (
                o.kind in (ToolKind.TOOL_ERROR, ToolKind.BAD_RESULT) and o.code in _TRANSIENT_CODES
            )
            if o.ok or not transient or self.tool_calls >= self.s.max_tool_calls_per_turn:
                break
            log.info(json.dumps({"event": "tool_retry", "tool": o.name, "code": o.code}))
            res = await self.call_tool(short_name, args, **kw)
        return res

    async def ensure_jars(self, *, quiet: bool = False) -> CallResult:
        """Danh sách hũ của chính người dùng (để ánh xạ tên hũ và lấy ngày mô phỏng); gọi một lần mỗi lượt, mọi bước sau dùng lại.

        `quiet=True`: chưa đọc thì đọc im lặng (chưa có thẻ tool, `call_tool(quiet=True)`); đã đọc im lặng thì chưa phát. Mặc định là
        phần của lượt DÙNG kết quả: lần đọc im lặng trước đó (lần đọc chỉ để dựng danh sách cho router) giờ mới phát thẻ tool."""
        if self._jars is None:
            self._jars = await self.call_tool_retry(
                "get_jar_balances", {}, compact=lambda o: compact_jars(o.payload or {}), block=None, quiet=quiet
            )
            if self._jars.outcome.ok:
                self._jar_rows = _jar_rows(self._jars.outcome.payload or {})
        if not quiet:
            self.announce_jars()
        return self._jars

    def announce_jars(self, before_result: Sequence[Any] = ()) -> None:
        """Phát thẻ tool của lần đọc ví im lặng (nếu còn giữ) và các khối `before_result` trước `TOOL_CALL_RESULT` của nó (quy tắc khối
        UI trước kết quả); lần đọc đã phát rồi thì chỉ phát các khối. Một lần."""
        held = self._jars.deferred if self._jars is not None else None
        if not held:
            for b in before_result:
                self.emit_block(b)
            return
        assert self._jars is not None
        self._jars.deferred = None
        *calls, result = held
        for e in calls:
            self.emit(e)
        for b in before_result:
            self.emit_block(b)
        self.emit(result)

    async def router_jars(self) -> list[dict[str, str]] | None:
        """Danh sách hũ người dùng đưa router chọn hũ chi (`router.router_jar_list`), đặt NGAY trước router.

        Frontend gửi danh sách hũ (mã, tên, kind, purpose; từ REST) trong `context` của lượt (`router.wallet_context`) thì dùng luôn,
        không đọc ví trước router (task 7, #39): danh sách đó chỉ để router chọn hũ chi, mọi tính toán sau vẫn dùng tool phía server. Không
        có (frontend cũ, dữ liệu đang tải lại) thì đọc ví một lần im lặng (không thẻ tool lên UI) và phần sau của lượt dùng lại lần đọc đó
        (`ensure_jars`; thẻ tool phát khi đó). Đọc lỗi thì None: router chạy không có danh sách (để trống hũ chi), lỗi được báo ở bước cần
        hũ như trước."""
        client = wallet_context(self.run_input.context)
        if client is not None:
            self._client_app_date = client.app_date
            log.info(json.dumps({"event": "router_jars", "source": "client", "jars": len(client.jars)}))
            return list(client.jars)
        try:
            jars = await self.ensure_jars(quiet=True)
        except Exception as exc:
            # Lỗi bất ngờ giữa lần gọi (không phải kết quả lỗi của tool): router vẫn chạy, không danh sách; nhớ lỗi như một kết quả lỗi
            # của tool để bước cần hũ báo lỗi đúng chỗ, không đọc lại.
            log.warning(json.dumps({"event": "router_jars_failed", "error": repr(exc)[:200]}))
            jars = self._jars = CallResult(
                ToolOutcome(
                    self.s.tool("get_jar_balances"),
                    ToolKind.UNAVAILABLE,
                    code=ErrorCode.INTERNAL_ERROR.value,
                    message=notices.GENERIC_ERROR_MESSAGE,
                    detail=f"lỗi giữa lần gọi: {type(exc).__name__}",
                ),
                None,
            )
        log.info(json.dumps({"event": "router_jars", "source": "server", "ok": jars.outcome.ok}))
        return router_jar_list(self._jar_rows) if jars.outcome.ok else None

    def router_today(self) -> date | None:
        """Ngày mô phỏng hôm nay đưa router (đếm kỳ của đặc tả hạn mục tiêu, V1): ngày của lần đọc ví ở lượt này, không có thì ngày frontend
        gửi kèm danh sách hũ; không có cả hai thì None. Mã tính hạn theo ngày của tool phía server (`date_today`)."""
        return self.app_date or self._client_app_date

    def date_today(self) -> date:
        """Hôm nay cho phép tính ngày trong tiến trình: ngày mô phỏng của lần đọc ví (tool phía server), không có thì ngày frontend gửi,
        không có cả hai thì ngày theo đồng hồ của ứng dụng (`block_app_date`)."""
        return self.app_date or self._client_app_date or self.block_app_date()

    async def resolve_date_spec(self, spec: Mapping[str, Any]) -> tuple[ResolvedDate | None, DateResolveError | None]:
        """Ngày của một đặc tả router trả, bằng `yofina_core.dates.resolve_date` TRONG TIẾN TRÌNH (không qua mạng): hôm nay là ngày mô
        phỏng của lượt (`date_today`). Ngày lương đã khai không có trong dữ liệu nào của lượt (không tool đọc nào của agent trả nó), nên
        chỉ mốc ngày lương (lỗi PROFILE_INCOMPLETE trong tiến trình) mới gọi tool `knowledge___resolve_date` qua Gateway, một lần: tool
        đọc hôm nay và ngày lương phía server theo người gọi. Trả (ngày và trường giải thích, None) hoặc (None, lỗi có mã)."""
        try:
            return resolve_date(spec, self.date_today()), None
        except DateResolveError as exc:
            if exc.code is not ErrorCode.PROFILE_INCOMPLETE:
                return None, exc
        res = await self.call_tool_retry("resolve_date", date_spec_args(spec), target="knowledge")
        outcome = res.outcome
        if outcome.ok:
            with contextlib.suppress(ValueError):
                return ResolvedDate.model_validate((outcome.payload or {}).get("data")), None
        code = ErrorCode.INTERNAL_ERROR
        with contextlib.suppress(ValueError):
            code = ErrorCode(outcome.code or "")
        return None, DateResolveError(code, outcome.message or notices.GENERIC_ERROR_MESSAGE)

    def emit_jars_block(self) -> None:
        """Hiện thẻ số dư từ lần đọc hũ đã có (dùng khi cần cho người dùng thấy số)."""
        if self._jars and self._jars.outcome.ok:
            with contextlib.suppress(ContractMismatch):
                self.emit_block(jar_summary_block(self._jars.outcome, self.trace_id))

    # --- viết câu trả lời -------------------------------------------------------------------
    async def write(self, task: str, question: str, compact: Mapping[str, Any]) -> None:
        if self.llm_down:
            return
        if task in SAID_AMOUNT_TASKS and (said := said_amounts(question)):
            # số tiền người dùng nói trong câu tra cứu là dữ kiện của writer (#39): lời nhắc lại đúng số đó có căn cứ, bộ kiểm không nới
            compact = {**compact, SAID_AMOUNTS_KEY: said}
        if task in PHASE4_TASKS:
            await self.write_buffered(
                task, question, compact, timeout=None, max_tokens=self.s.writer_max_tokens
            )
            return
        memory = await self.memory_block(compact) if task in MEMORY_TASKS else ""
        try:
            text = await self.emit_text(
                write_stream(
                    self.llm,
                    task=task,
                    question=question,
                    compact=compact,
                    scope=self.scope,
                    max_tokens=self.s.writer_max_tokens,
                    turn_limit=self.s.writer_turn_limit,
                    output_token_limit=self.s.writer_output_token_limit,
                    memory=memory,
                )
            )
        except Exception as exc:
            self.llm_failed(exc)
            return
        if text and (bad := check_grounding(text, compact)):
            log.warning(json.dumps({"event": "numeric_ungrounded", "values": bad[:5]}))
            self.degrade_code = self.degrade_code or "NUMERIC_UNVERIFIED"

    async def write_buffered(
        self, task: str, question: str, compact: Mapping[str, Any], *, timeout: float | None, max_tokens: int
    ) -> None:
        """Kiểm trọn phần lời trước khi phát. Bỏ phần lời nếu quá hạn hoặc gặp lỗi."""
        if self.llm_down or self.model_calls_left() < 1:
            return
        memory = await self.memory_block(compact) if task in MEMORY_TASKS else ""

        async def collect() -> str:
            parts = []
            async for delta in write_stream(
                self.llm,
                task=task,
                question=question,
                compact=compact,
                scope=self.scope,
                max_tokens=max_tokens,
                turn_limit=self.s.writer_turn_limit,
                output_token_limit=self.s.writer_output_token_limit,
                memory=memory,
            ):
                parts.append(delta)
            return "".join(parts)

        try:
            text = await asyncio.wait_for(collect(), timeout=timeout)
        except TimeoutError:
            log.info(json.dumps({"event": "writer_timeout", "task": task, "seconds": timeout}))
            return
        except Exception as exc:
            self.llm_failed(exc)
            return
        if not text.strip():
            return
        if check_grounding(text, compact) or (
            task in PHASE4_TASKS and has_ungrounded_numbers(text, compact)
        ):
            log.warning(json.dumps({"event": "numeric_ungrounded", "task": task}))
            return
        gr = await self.check_output(text)
        if gr is not None and gr.blocked:
            return
        await self.emit_fixed_text(text)

    async def check_output(self, text: str) -> GuardrailResult | None:
        """Guardrail đầu ra cho văn bản hoàn chỉnh trước khi phát (None nếu không có guardrail)."""
        g = self.d.guardrail
        if g is None or not g.enabled:
            return None
        with self.step("guardrail_out"):
            res = await g.check(mask_pii(text).text, "OUTPUT")
        self.extra_rules["guardrail_output"] = B.RuleCheck(
            rule_id="guardrail_output",
            label="Lọc nội dung đầu ra",
            outcome="fail" if res.blocked else "pass",
        )
        return res

    # --- điều khiển -------------------------------------------------------------------------
    async def execute(self) -> None:
        completed = False
        try:
            try:
                async with asyncio.timeout(self.s.run_timeout_seconds):
                    await self.flow()
            except TimeoutError:
                log.warning(
                    json.dumps({"event": "turn_timeout", "seconds": self.s.run_timeout_seconds})
                )
                self.degrade_code = self.degrade_code or ErrorCode.RATE_LIMITED.value
            except asyncio.CancelledError:
                raise
            except Exception:
                log.exception("lượt hội thoại lỗi ngoài dự kiến")
                self.degrade_code = self.degrade_code or ErrorCode.INTERNAL_ERROR.value
            self.flush_degraded_notice()
            completed = True
        finally:
            # Dựng việc ghi TRƯỚC khi phát RUN_FINISHED (bản ghi lượt chụp đúng lúc lượt xong), chạy nó SAU (#11).
            jobs: list[Awaitable[None]] = []
            if completed:
                try:
                    jobs = self.persist_jobs()
                except Exception:  # dựng bản ghi lỗi không được chặn RUN_FINISHED
                    log.exception("dựng việc ghi lượt lỗi")
            self.emit(
                ev.run_finished(
                    self.run_input,
                    result={
                        "trace_id": self.trace_id,
                        "intent": self.intent,
                        # suy giảm: model lỗi (degrade_code) hoặc Verifier rơi vào đường dự phòng (verified=False, như bản ghi lượt)
                        "degraded": self.degrade_code is not None or self.verified is False,
                        "model_calls": self.scope.calls,
                        "tool_calls": self.tool_calls,
                        "verifier_rounds": self.whatif.attempts if self.whatif else 0,
                    },
                    usage=self.scope.usage_by_model(),
                )
            )
            self.queue.put_nowait(_DONE)
            # Chạy nền, ngoài tác vụ của luồng SSE (stream_turn hủy tác vụ đó khi client ngắt): ghi lượt rồi mới đóng phiên MCP.
            task = asyncio.get_running_loop().create_task(self.persist_then_close(jobs))
            _PERSISTING.add(task)
            task.add_done_callback(_PERSISTING.discard)
            agent_memory.schedule_remember(self)  # sau RUN_FINISHED, chạy nền: không làm chậm lượt

    def turn_record(self) -> dict[str, Any]:
        """Bản ghi lượt (`agent_turn`): một lần mỗi lượt, do mã dựng từ dấu vết, không do LLM viết."""
        extra = list(self.extra_rules.values())
        outcome = self.outcome
        if self.intent == "out_of_scope" and outcome == "ok":
            outcome = "rejected"
        measured_bases = [b for b in self.bases if b.get("coverage") is not None]
        record = trace.build_record(
            trace_id=self.trace_id,
            conversation_id=self.conversation_id,
            intent=self.intent,
            outcome=outcome,
            code=self.outcome_code or self.degrade_code,
            outcomes=self.tool_log,
            suitability=self.suitability,
            extra_rules=extra,
            bases=measured_bases,
            blocks=list(self.blocks.values()),
            usage_by_model=self.scope.usage_by_model(),
            model_calls=self.scope.calls,
            steps=self.steps,
            duration_ms=int((time.perf_counter() - self._t0) * 1000),
            verified=self.verified,
        )
        tool_steps = sum(trace.TOOL_SEP in s.step for s in self.steps)
        kept = sum(trace.TOOL_SEP in s["step"] for s in record["step_timings"])
        if kept < tool_steps:  # quá maxItems của `TraceStep[]`: đã bỏ bớt lần gọi `ok` lặp lại (trace.step_timings)
            log.info(json.dumps({"event": "trace_steps_truncated", "tool_calls": tool_steps, "kept": kept}))
        if self.intent == "resilience" and self.bases and not measured_bases:
            basis = self.bases[0]
            record["confidence"] = B.ExplainConfidence(
                band=basis["confidence_band"],
                reasons=[f"Dự báo dựa trên {basis['history_days']} ngày dữ liệu."],
            ).model_dump()
        return record

    def persist_jobs(self) -> list[Awaitable[None]]:
        """Việc ghi lượt (kể cả lượt suy giảm hoặc chỉ có chữ) và bản ghi lượt, dựng lúc lượt xong; chạy sau `RUN_FINISHED`."""
        assistant_text = "\n\n".join(self.assistant_parts)
        jobs: list[Awaitable[None]] = []
        if self.blocks or self.user_text or assistant_text:
            blocks, user_text = list(self.blocks.values()), self.user_text
            jobs.append(
                self._persist_with_retry(
                    "turn_blocks",
                    lambda: self.d.store.save(
                        tools=self.tools,
                        conversation_id=self.conversation_id,
                        trace_id=self.trace_id,
                        blocks=blocks,
                        user_text=user_text,
                        assistant_text=assistant_text,
                    ),
                    self.s.turn_blocks_timeout_seconds,
                )
            )
        if self.intent is not None:
            record = self.turn_record()
            jobs.append(
                self._persist_with_retry(
                    "turn_record",
                    lambda: self.d.records.save(tools=self.tools, record=record),
                    self.s.turn_record_timeout_seconds,
                )
            )
        return jobs

    async def _persist_with_retry(
        self, job: str, save: Callable[[], Awaitable[bool]], timeout: float
    ) -> None:
        """Một việc ghi, thử lại một lần nếu lỗi hoặc quá giờ (cả hai tool ghi idempotent theo trace_id).

        Tool trả lỗi nghiệp vụ (store trả False, đã tự ghi log) thì không thử lại.
        """
        for attempt in (1, 2):
            try:
                await asyncio.wait_for(save(), timeout=timeout)
                return
            except TimeoutError:
                log.warning(json.dumps({"event": "turn_persist_timeout", "job": job, "attempt": attempt}))
            except Exception as exc:
                log.warning(
                    json.dumps(
                        {"event": "turn_persist_error", "job": job, "attempt": attempt, "error": repr(exc)[:200]}
                    )
                )

    async def persist_then_close(self, jobs: Sequence[Awaitable[None]]) -> None:
        """Chạy nền sau `RUN_FINISHED`: ghi lượt (song song) rồi đóng phiên MCP. Lỗi ghi không làm hỏng lượt."""
        try:
            await asyncio.gather(*jobs, return_exceptions=True)
        finally:
            with contextlib.suppress(Exception):
                await self.tools.aclose()

    async def flow(self) -> None:
        found = ev.last_user_text(self.run_input)
        if found is None:
            self.emit_notice(
                kind="error",
                code=ErrorCode.PARAMS_INVALID.value,
                title=notices.DEFAULT_ERROR_TITLE,
                message=notices.EMPTY_INPUT_MESSAGE,
            )
            return
        raw_question, index = found
        # L0: che PII trước khi vào LLM, vào log và vào bản lưu
        question = mask_pii(raw_question).text
        self.user_text = question
        window = {
            "before_index": index,
            "max_messages": self.s.history_messages,
            "max_chars": self.s.history_chars_per_message,
        }
        self.history = mask_pii(ev.format_history(self.run_input, **window)).text
        self.history_basis = [
            mask_pii(text).text for label, text in ev.history_entries(self.run_input, **window) if label != ev.ASSISTANT_LABEL
        ]
        # trần lượt chat theo tài khoản (#13): trước mọi lời gọi model, bộ nhớ và tool
        if not await self.within_quota():
            return
        agent_memory.start_recall(self, question)  # đọc bộ nhớ song song với router và Guardrail
        if (prewarm := getattr(self.tools, "prewarm", None)) is not None:
            # mở phiên MCP song song với router (#11); aclose chờ phiên mở xong nên không sót phiên
            self._prewarm_task = asyncio.create_task(prewarm())

        await self.ensure_llm()
        routed = await self.classify_guarded(question, self.history)
        if routed is None:
            return
        self.intent = routed.intent
        if await self.answer_keep_previous(routed, question, index):
            return
        # Câu trả lời cho câu hỏi lại: giữ tham số của câu đang chờ (số tiền, người nhận, hũ...) bằng mã, không trông vào model nhớ.
        pending = self.pending_params_before(index)
        merged = merge_pending(routed, question, pending)
        if pending is not None:
            # Lượt này tiếp nối chuỗi chưa hoàn tất (trả lời câu hỏi đang chờ): các loại câu hỏi đã có trong chuỗi không phát lại
            jar_names = pending.get("_jar_names") or ()
            prompt = pending.get("_prompt")
            tapped = prompt is not None and prompt.chip(question, jar_names) is not None
            if routed.params.answers_pending is True or tapped:
                self.asked_kinds = frozenset(pending.get("_asked") or ())
        # Cụm chỉ hạn chỉ có vì mã đọc lại câu cũ (router lượt này không nhắc lại, không có đặc tả): không dùng cách đọc bằng mã cho nó (V1)
        self._date_from_history = (
            merged.params.date_text is not None
            and routed.params.date_text is None
            and merged.params.date_spec is None
            and merged.params.date_text == (pending or {}).get("date_text")
        )
        if merged is not routed and (pending or {}).get("_text"):
            # câu này trả lời câu hỏi lại: bước cần nguyên câu người dùng (lập lộ trình theo ràng buộc họ nêu, C4) nhận câu yêu cầu gốc
            # cùng câu trả lời
            self.request_text = f"{pending['_text']}\n{question}"  # type: ignore[index]
        routed = merged
        # Số tiền bằng ngoại tệ là tham số của câu hỏi, không phải ý định: đổi sang VND bằng tool tỷ giá TRƯỚC khi hỏi lại ô thiếu,
        # để mọi đường dùng amount_vnd chạy như câu hỏi bằng VND (fx_chat). Tool lỗi thì đã có `notice`, kết thúc lượt.
        if routed.params.currency is not None:
            converted = await convert_foreign_amount(self, routed)
            if converted is None:
                return
            routed = converted
        handler = self._intent_handlers()[routed.intent]
        if routed.intent == "what_if":
            routed = purchase_funding(routed, question, self._router_jar_list or self._jar_rows, pending)
            routed = await self.inherit_amended_item(routed)
        elif routed.intent == "affordability":
            routed = await self.infer_pay_jar(routed)
        # Chỉ ý định có ô bắt buộc mới hỏi lại (clarify.CLARIFY_INTENTS); handler khác tự xử lý phần còn thiếu.
        if req := resolve_clarify(routed) or await self.unknown_jar_clarify(routed):
            await self.emit_clarify(req, routed)
            return
        self.memory_action = routed.params.memory_action
        await handler(routed, question)

    def _intent_handlers(self) -> dict[Intent, Callable[[IntentResult, str], Awaitable[None]]]:
        return {
            "lookup": self.on_lookup,
            "what_if": self.on_what_if,
            "affordability": self.on_affordability,
            "profile_update": self.on_profile_update,
            "move": self.on_move,
            "out_of_scope": self.on_out_of_scope,
            "chitchat": self.on_chitchat,
            "resilience": self.on_resilience,
            "stress": self.on_stress,
            "roadmap": self.on_roadmap,
            "behavior": self.on_behavior,
            "knowledge": lambda r, q: (on_exchange_rate if r.params.currency else on_knowledge)(self, r, q),
            "ingest": lambda r, q: on_ingest(self, r, q),
            "memory": lambda r, q: agent_memory.on_memory(self, r, q),
        }

    async def inherit_amended_item(self, routed: IntentResult) -> IntentResult:
        """Đổi số tiền khoản vừa chạy (router: `same_item` true): khoản là spec chính của dòng MỚI NHẤT của `list_scenarios`
        (`whatif.latest_item`, không theo nhãn). Số tiền mới thắng; nhãn đã lưu giữ nguyên; hũ và cách trả gốc giữ nguyên, trừ khi câu mới
        nêu hũ hay cách trả khác (lựa chọn mới rõ ràng thắng). BnPL giữ Trả sau. Không đọc được hay không có khoản: không đổi gì, câu coi là
        khoản mới (hỏi như cũ, không đoán). `same_item` false/null: khoản mới, không kế thừa."""
        p = routed.params
        if p.same_item is not True or routed.intent != "what_if" or not self.conversation_id:
            return routed
        item = await latest_item(self)
        if item is None:
            return routed
        spec = item.spec
        updates: dict[str, Any] = {"label": spec.get("label") or p.label}
        if p.amount_vnd is None and isinstance(spec.get("amount_vnd"), int):
            updates["amount_vnd"] = spec["amount_vnd"]
        explicit = p.jar_text is not None or p.funding is not None
        if not explicit and spec.get("kind") == "bnpl_purchase":
            updates.update(funding="credit", scenario_kind="bnpl_purchase")
        elif not explicit:
            updates["scenario_kind"] = "one_time_purchase"
            code = str(spec.get("jar_code") or "")
            await self.ensure_jars(quiet=True)
            name = next((str(j["name"]) for j in self._jar_rows if j.get("code") == code), None)
            if name is None:
                return routed  # hũ đã lưu không còn trong ví: hỏi hũ như khoản mới
            updates.update(jar_text=name, funding="jar")
        self.amended = item
        return routed.model_copy(update={"params": p.model_copy(update={k: v for k, v in updates.items() if v is not None})})

    def _pending_messages(self, end: int) -> list[tuple[str, str]]:
        """(vai, chữ) các tin trước `end` (bỏ dòng hệ thống, đã che PII) cho `router.pending_params`."""
        return [
            (m.role, mask_pii(ev.message_text(m)).text)
            for m in self.run_input.messages[:end]
            if m.role in ("user", "assistant") and ev.message_text(m)
        ]

    def _jar_names(self) -> list[str]:
        """Tên các hũ của ví (danh sách hũ của lượt) để nhận ra chip "Hũ {tên}"."""
        names = [str(j["name"]) for j in [*self._router_jar_list, *self._jar_rows] if j.get("name")]
        return list(dict.fromkeys(names))

    def pending_params_before(self, index: int) -> dict[str, Any] | None:
        """Câu đang chờ trả lời câu hỏi lại (đọc bằng mã) từ các tin trước `index` (bỏ dòng hệ thống, đã che PII). Tên hũ của ví (danh
        sách hũ của lượt) để nhận ra chip "Hũ {tên}"."""
        # Câu giữ/bỏ (có marker) là một câu hỏi của chuỗi như các câu khác: lịch sử pay -> keep -> pay vẫn khôi phục được lựa chọn giữ/bỏ
        return pending_params(self._pending_messages(index), jar_names=self._jar_names())

    async def answer_keep_previous(self, routed: IntentResult, question: str, index: int) -> bool:
        """Người dùng trả lời câu "vẫn giữ khoản trước chứ" (lượt trước agent hỏi để gộp kịch bản). True nếu đã xử lý lượt.

        Trạng thái của khoản mới đọc bằng mã từ CẢ chuỗi hỏi lại đến câu giữ/bỏ (`router.pending_params`, không chỉ câu ngay trước): câu
        gốc (`_text`), số tiền, và hũ người dùng đã chọn ở câu hỏi hũ. Hũ đó truyền vào `purchase_funding` như câu trả lời đang chờ, nên
        câu giữ/bỏ không hỏi hũ lại. Router chỉ quyết định GIỮ hay BỎ (đo trên model thật: đúng ổn định); khoản mới chạy lại từ câu gốc,
        không nhờ model ghép hai câu có hai số tiền. Bấm chip thì giữ/bỏ theo đúng chuỗi chip. Guardrail chặn (ra out_of_scope) thì không
        đi đường này.
        """
        asked = ev.keep_question_index(self.run_input, before_index=index, marker=notices.KEEP_PREVIOUS_MARKER)
        if asked is None or routed.intent == "out_of_scope":
            return False
        chips = [c["value"] for c in notices.KEEP_PREVIOUS_CHIPS]
        if question.strip() == chips[0]:
            keep: bool | None = True
        elif question.strip() == chips[1]:
            keep = False
        else:
            keep = routed.params.keep_previous if routed.intent == "what_if" else None
        if keep is None:
            return False
        chain = pending_params(self._pending_messages(asked + 1), jar_names=self._jar_names())
        if chain is None or "_text" not in chain:
            return False
        self.asked_kinds = chain.get("_asked", frozenset())
        pending_q = chain["_text"]  # type: ignore[index]
        carried = {k: v for k, v in chain.items() if not k.startswith("_") and k in IntentParams.model_fields and k != "keep_previous"}
        pending_history = mask_pii(
            ev.format_history(
                self.run_input,
                before_index=asked,
                max_messages=self.s.history_messages,
                max_chars=self.s.history_chars_per_message,
            )
        ).text
        self.intent = "what_if"
        r = IntentResult(
            intent="what_if",
            params=IntentParams(**carried, keep_previous=keep, answers_pending=True),
            confidence=routed.confidence,
            needs_clarification=False,
        )
        r = purchase_funding(r, pending_q, self._router_jar_list or self._jar_rows, chain)
        self.whatif = await run_what_if(self, r, pending_q, pending_history)
        if self.whatif.spec is None and not self.whatif.handled:
            t, m = notices.SCENARIO_UNBUILDABLE
            self.emit_notice(kind="error", code=ErrorCode.SCENARIO_INVALID.value, title=t, message=m)
        return True

    async def classify_guarded(self, question: str, history: str) -> IntentResult | None:
        """Router song song với Guardrail đầu vào. Guardrail chặn thì coi là ngoài phạm vi (kết quả của router bị bỏ)."""
        g = self.d.guardrail
        gtask = None
        if g is not None and g.enabled:
            gtask = asyncio.create_task(self._timed_guardrail(g, question))
        routed = await self.classify(question, history)
        if gtask is not None:
            gr = await gtask
            self.guardrail_input = gr
            self.extra_rules["guardrail_input"] = B.RuleCheck(
                rule_id="guardrail_input",
                label="Lọc nội dung đầu vào",
                outcome="fail" if gr.blocked else "pass",
            )
            if gr.blocked:
                self.guardrail_reason = gr.reason
                return IntentResult(
                    intent="out_of_scope", params=IntentParams(), confidence=1.0, needs_clarification=False
                )
        return routed

    async def _timed_guardrail(self, g: Guardrail, text: str) -> GuardrailResult:
        with self.step("guardrail_in"):
            return await g.check(text, "INPUT")

    async def classify(self, question: str, history: str) -> IntentResult | None:
        """Khớp cú sốc theo cấu hình trước, sau đó dùng router LLM hoặc luật dự phòng."""
        if (shock_id := match_shock_id(question)) is not None:
            return IntentResult(
                intent="stress",
                params=IntentParams(shock_id=shock_id),
                confidence=1.0,
                needs_clarification=False,
            )
        router_format_failed = False
        if not self.llm_down:
            jars = await self.router_jars()
            self._router_jar_list = list(jars or [])
            try:
                with self.step("router"):
                    res = await route(
                        self.llm,
                        question,
                        history,
                        max_attempts=self.s.router_max_attempts,
                        max_tokens=self.s.router_max_tokens,
                        scope=self.scope,
                        jars=jars,
                        today=self.router_today(),
                        said=self.history_basis,
                    )
                value = checked_spend_jar(res.value, jars)
                # Đầu ra router (mã và tên trường có giá trị, không chữ người dùng): chẩn đoán được lượt trên app mà không gọi lại model.
                log.info(json.dumps({"event": "routed", **routed_summary(value)}, ensure_ascii=False))
                return value
            except StructuredOutputError:
                router_format_failed = True
                log.warning('{"event": "router_format_failed"}')
            except Exception as exc:  # ModelBudgetExceeded, AllModelsFailed, lỗi mạng...
                self.llm_failed(exc)
        fallback = classify_by_rules(question)
        log.info(
            json.dumps(
                {"event": "router_fallback", "intent": fallback.intent if fallback else None}
            )
        )
        if fallback is None and router_format_failed:
            await self.emit_fixed_text(notices.ROUTER_REPHRASE)
        elif fallback is None:
            self.flush_degraded_notice(message_override=notices.DEGRADED["NOT_UNDERSTOOD"])
        else:
            self.intent = fallback.intent
        return fallback

    # --- tra cứu (đường nhanh) --------------------------------------------------------------
    async def on_lookup(self, r: IntentResult, question: str) -> None:
        kind = r.params.lookup_kind or "balance"
        await {
            "balance": self.on_balance,
            "transactions": self.on_transactions,
            "forecast": self.on_forecast,
            "obligations": self.on_obligations,
        }[kind](r, question)

    async def on_balance(self, r: IntentResult, question: str) -> None:
        """Thẻ số dư từ lần đọc ví của lượt (đọc trước router, hoặc đọc ở đây khi router đã có danh sách hũ của frontend): không đọc lần
        hai. Khối số dư phát trước `TOOL_CALL_RESULT` của lần đọc như mọi tool có khối. Kết quả sai hợp đồng khối thì báo lỗi như khi dựng
        khối trong `call_tool`."""
        jars = await self.ensure_jars(quiet=True)
        outcome, block = jars.outcome, None
        if outcome.ok:
            try:
                block = jar_summary_block(outcome, self.trace_id)
            except ContractMismatch as exc:
                outcome = ToolOutcome(
                    outcome.name,
                    ToolKind.BAD_RESULT,
                    code=ErrorCode.INTERNAL_ERROR.value,
                    message=notices.GENERIC_ERROR_MESSAGE,
                    detail=str(exc)[:300],
                    args=outcome.args,
                )
        if block is None or jars.compact is None:
            self.announce_jars()
            self.tool_failure(outcome)
            return
        self.announce_jars(before_result=[block])
        await self.write("balance", question, jars.compact)

    async def on_obligations(self, r: IntentResult, question: str) -> None:
        res = await self.call_tool_retry(
            "get_obligations", {}, compact=lambda o: compact_obligations(o.payload or {})
        )
        if not res.outcome.ok:
            self.tool_failure(res.outcome)
            return
        assert res.compact is not None
        await self.write("obligations", question, res.compact)

    async def on_transactions(self, r: IntentResult, question: str) -> None:
        p = r.params
        jars = await self.ensure_jars()
        if not jars.outcome.ok:
            self.tool_failure(jars.outcome)
            return
        args: dict[str, Any] = {}
        want = p.jar_text or (
            question if self.llm_down else None
        )  # suy giảm: dò tên hũ trong cả câu
        if want:
            match = resolve_jar(want, self._jar_rows)
            if match.status == "ok":
                args["jar"] = match.code
            elif p.jar_text:
                await self.ask_which_jar("hũ cần tra giao dịch", p.jar_text, match, question)
                return
        limit = p.limit if p.limit and p.limit > 0 else self.s.transactions_default_limit
        args["limit"] = min(limit, self.s.transactions_max_limit)
        if p.days_back and p.days_back > 0 and self.app_date:
            args["to_date"] = self.app_date.isoformat()
            args["from_date"] = (self.app_date - timedelta(days=p.days_back)).isoformat()
        names = {j["code"]: j["name"] for j in self._jar_rows}
        res = await self.call_tool_retry(
            "query_transactions",
            args,
            compact=lambda o: compact_transactions(o.payload or {}, names, args["limit"]),
        )
        if not res.outcome.ok:
            self.tool_failure(res.outcome)
            return
        assert res.compact is not None
        await self.write("transactions", question, res.compact)

    async def on_forecast(self, r: IntentResult, question: str) -> None:
        """Dự báo MỘT hũ: ánh xạ tên hũ bằng dữ liệu của tool, gọi `forecast___get_forecast`, phát khối `forecast_timeline` (số của tool)
        rồi để model nhỏ viết 1 đến 2 câu từ bản gọn."""
        jars = await self.ensure_jars()
        if not jars.outcome.ok:
            self.tool_failure(jars.outcome)
            return
        p = r.params
        want = p.jar_text or (
            question if self.llm_down else None
        )  # suy giảm: dò tên hũ trong cả câu
        match = resolve_jar(want, self._jar_rows) if want else JarMatch("empty")
        if match.status != "ok" and not p.jar_text and match.status in ("empty", "none"):
            # Không nói hũ nào ("hũ nào sắp cạn?", "dự báo các hũ"): đọc dự báo mọi hũ thay vì hỏi lại hũ nào.
            await self.on_forecast_all()
            return
        if match.status != "ok":
            await self.ask_which_jar("hũ cần xem dự báo", p.jar_text or "", match, question)
            return
        res = await self.call_tool_retry(
            "get_forecast",
            {"jar": match.code},
            target="forecast",
            compact=lambda o: compact_forecast(o.payload or {}),
            block=forecast_block,
        )
        if not res.outcome.ok:
            self.tool_failure(res.outcome)
            return
        assert res.compact is not None
        self.note_basis(_forecast_basis(res.outcome.payload))
        await self.write("forecast", question, res.compact)

    async def on_forecast_all(self) -> None:
        """Dự báo của MỌI hũ ("hũ nào sắp cạn?"): `get_forecast` song song cho từng hũ, câu trả lời dựng bằng mã từ số của tool
        (hũ cạn trước kỳ lương theo ngày cạn sớm nhất, hũ có thể cạn trước ngày lương, hũ sát, hũ đủ), biểu đồ của hũ cạn sớm nhất (hoặc
        hũ đầu tiên của nhóm kế tiếp). Không hỏi lại."""
        rows = self._jar_rows[: max(self.s.max_tool_calls_per_turn - self.tool_calls, 0)]
        if not rows:
            self.emit_jars_block()
            return
        results = await asyncio.gather(
            *[
                self.call_tool_retry(
                    "get_forecast",
                    {"jar": j["code"]},
                    target="forecast",
                    compact=lambda o: compact_forecast(o.payload or {}),
                    block=forecast_block,
                    emit=False,
                )
                for j in rows
            ]
        )
        done = [(j, res) for j, res in zip(rows, results, strict=True) if res.outcome.ok and res.compact]
        if not done:
            self.tool_failure(results[0].outcome, empty_codes=_EMPTY_STATE_CODES)
            return
        missing = [str(j["name"]) for j, res in zip(rows, results, strict=True) if not (res.outcome.ok and res.compact)]
        compacts = [res.compact for _, res in done if res.compact]
        overview = _with_may_run_out(compact_forecast_overview(compacts, missing), compacts)
        self.compacts["get_forecast"] = overview
        by_name = {res.compact["jar"]: res for _, res in done if res.compact}
        if overview["runout_before_payday"]:
            shown_name = overview["runout_before_payday"][0]["jar"]
        else:  # hũ có thể cạn trước ngày lương (hũ thưa hụt) đứng trước hũ sát
            rest = overview["may_run_out_before_payday"] or overview["tight"]
            shown_name = rest[0] if rest else None
        shown = by_name.get(shown_name) if shown_name else None
        for _, res in done:
            basis = _forecast_basis(res.outcome.payload)
            if res is shown:
                self.note_basis(basis)  # notice độ tin cậy thấp chỉ cho hũ có biểu đồ
            elif basis:
                self.bases.append(basis)
        if shown is not None and shown.block is not None:
            self.emit_block(shown.block)
        await self.emit_fixed_text(forecast_overview_text(overview, chart_jar=shown_name if shown else None))

    async def on_resilience(self, r: IntentResult, question: str) -> None:
        res = await self.call_tool_retry(
            "get_resilience_score",
            {},
            target="forecast",
            compact=lambda o: compact_resilience(o.payload or {}),
            block=resilience_block,
        )
        if not res.outcome.ok:
            self.tool_failure(res.outcome, empty_codes=_EMPTY_STATE_CODES)
            return
        assert res.compact is not None and isinstance(res.block, B.ResilienceScoreBlock)
        self.note_basis(res.block.data.basis.model_dump())
        await self.write("resilience", question, res.compact)

    async def on_behavior(self, r: IntentResult, question: str) -> None:
        # phase 5 (luồng B): thói quen chi tiêu -> khối behavior_insight (yofina_agent.behavior_chat)
        await behavior_chat.answer(self, r, question)

    async def on_stress(self, r: IntentResult, question: str) -> None:
        shocks = load_shock_set()
        shock_id = r.params.shock_id
        if shock_id is None or shocks.get(shock_id) is None:
            await self.emit_clarify(
                ClarifyRequest(
                    slot="other",
                    question=notices.STRESS_QUESTION,
                    chips=[
                        ClarifyChipIn(label=shock.label[:40], value=notices.STRESS_CHIP_VALUE.format(label=shock.label))
                        for shock in shocks.shocks[:6]
                    ],
                ),
                r,
            )
            return
        res = await self.call_tool_retry(
            "stress_test",
            {"shock_id": shock_id},
            target="forecast",
            compact=lambda o: compact_stress(o.payload or {}),
            block=stress_block,
        )
        if not res.outcome.ok:
            self.tool_failure(res.outcome, empty_codes=_EMPTY_STATE_CODES)
            return
        assert res.compact is not None
        await self.write("stress", question, res.compact)

    async def on_roadmap(self, r: IntentResult, question: str) -> None:
        action = r.params.roadmap_action
        # Muốn sửa một bước (router: roadmap_action="edit_step"): chat chưa có tool sửa bước, nên chỉ ra bước và chỗ sửa.
        if action == "edit_step":
            await self.on_roadmap_step_edit(r, question)
            return
        # Tin `roadmap_action` của router (C2, #39): "view" thì chỉ xem, không bao giờ lưu bản mới hay bỏ bản đang chờ, kể cả khi câu
        # nêu số tiền hoặc hạn ("lộ trình hiện tại có kịp ... không"). Router để trống mà câu nêu mục tiêu: đã có bản đang dùng thì hỏi
        # đúng một câu (lập bản mới hay xem bản đang dùng); chưa có bản nào thì lập (không có gì để xem).
        states_goal = _states_goal(r.params)
        if action is None and states_goal:
            if await self.ask_roadmap_choice(r):
                return
            action = "create"
        create = action == "create"
        goal: UserGoal | None = None
        if create and states_goal:
            # Mục tiêu của bản mới: hạn (router đổi ra ngày; chưa rõ thì hỏi một câu), rồi hũ của mục tiêu (chưa rõ thì hỏi một câu); lượt
            # trả lời ghép với câu này bằng mã (`router.merge_pending`) rồi lập theo mục tiêu đó.
            goal = await self.roadmap_user_goal(r)
            if self._goal_asked:
                return
        # Lập: đọc bản mới nhất (biết bản đề xuất đang chờ sẽ bị thay). Xem: luôn là bản ĐANG DÙNG (#39): bản mới nhất có thể là bản đề
        # xuất vừa bị bỏ ("Giữ bản cũ") hay đang chờ chọn, không phải "lộ trình hiện tại" người dùng hỏi; trang Lộ trình mở cùng bản này.
        which = "latest" if create else "active"
        res = await self.call_tool_retry(
            "get_roadmap",
            {"which": which},
            target="planner",
            compact=lambda o: compact_roadmap(o.payload or {}),
            block=roadmap_block,
            emit=not create,
        )
        if res.outcome.code == ErrorCode.ROADMAP_NOT_FOUND.value:
            # chưa có phiên bản nào: `which: active` cũng lấy bản mới nhất khi chưa có bản đang dùng (`app_get_roadmap`), nên kết quả này
            # cũng là kết quả đọc bản mới nhất; lập bản đầu không đọc lại
            await self.on_roadmap_missing(r, question, latest_outcome=res.outcome, user_goal=goal)
            return
        if not res.outcome.ok:
            self.tool_failure(res.outcome)
            return
        if create:
            base, versions = await self.roadmap_base(res.outcome)
            await self.generate_roadmap(
                "user_request", question, latest_outcome=base, user_goal=goal, versions=versions
            )
            return
        assert res.compact is not None
        compact = res.compact
        names = {str(j["code"]): str(j["name"]) for j in self._jar_rows}
        if funding := compact_roadmap_funding(res.outcome.payload or {}, names):
            compact = {**compact, "funding_transfers": funding}
        resolved: ResolvedDate | None = None
        if states_goal:
            # câu XEM có nêu số tiền hoặc hạn ("bản đang dùng có kịp ... không"): dữ kiện cho writer, không lập, không lưu gì
            facts = _asked_goal_facts(r.params)
            if r.params.date_spec is not None:
                resolved, _ = await self.resolve_date_spec(r.params.date_spec)
                if resolved is not None:
                    facts["han"] = resolved_date_facts(resolved)  # hạn đã tính kèm mốc đã dùng: nói được theo cách người dùng nói
            # bản đang xem có đúng mục tiêu này không (#39): không có thì chưa có phép tính kịp hay không cho nó, và đó là lý do thật
            facts["co_trong_ban_nay"] = _goal_in_version(r.params, resolved, res.outcome.payload)
            compact = {**compact, "muc_tieu_nguoi_dung_hoi": facts}
        said = len(self.assistant_parts)
        await self.write("roadmap", question, compact)
        if len(self.assistant_parts) == said:
            # writer không viết được (số không có căn cứ, hết lượt gọi model, Guardrail chặn): câu dựng bằng mã từ bản vừa đọc
            await self.roadmap_view_fallback(r, res.outcome, asked_goal=states_goal, resolved=resolved)

    async def roadmap_view_fallback(
        self, r: IntentResult, outcome: ToolOutcome, *, asked_goal: bool, resolved: ResolvedDate | None
    ) -> None:
        """Câu trả lời an toàn của lượt xem lộ trình khi lời của writer bị bỏ: lời kết dựng bằng mã từ dữ liệu khối như lượt lập
        (`_roadmap_closing`). Câu xem có nêu mục tiêu ("bản đang dùng có kịp gom ... không") thì chỉ nói bản đang dùng là bản nào rồi hỏi
        lại đúng một câu lập bản mới theo mục tiêu đó hay xem bản đang dùng (`emit_roadmap_choice`, `resolved`: hạn đã tính ở lượt này):
        chưa có phép tính nào cho mục tiêu người dùng vừa hỏi, nên câu khả năng kịp của các mục tiêu trong bản (`roadmap_outlook`) không
        được đọc như câu trả lời cho mục tiêu đó."""
        data = _roadmap_of(outcome)
        if data is None:
            return
        if not asked_goal:
            await self.emit_fixed_text(_roadmap_closing(data, None, None))
            return
        await self.emit_fixed_text(_roadmap_version_sentence(data))
        await self.emit_roadmap_choice(r, resolved)

    async def emit_roadmap_choice(self, r: IntentResult, resolved: ResolvedDate | None) -> None:
        """Khối `clarify` lập bản mới hay xem bản đang dùng (hai chip `ROADMAP_CHOICE_CHIPS`): câu hỏi nói lại chữ chỉ hạn của người
        dùng kèm ngày đã tính từ đặc tả hạn (`resolved`, nếu tính được), nên bấm chip lập thì không phải hỏi hạn lần nữa."""
        p = r.params
        question = roadmap_choice_question(
            p.amount_vnd, p.date_text, resolved.date if resolved else None, before=_before_anchor(resolved)
        )
        chips = [ClarifyChipIn(label=label, value=value) for label, value, _ in ROADMAP_CHOICE_CHIPS]
        await self.emit_clarify(ClarifyRequest(slot="other", question=question[:200]), r, chips=chips)

    async def ask_roadmap_choice(self, r: IntentResult) -> bool:
        """Câu lộ trình nêu mục tiêu mà router không nói xem hay lập (C2): đã có bản đang dùng thì hỏi đúng một câu kèm hai chip (lập bản
        mới, xem bản đang dùng; `emit_roadmap_choice`) và kết thúc lượt; True nếu đã hỏi. Không có bản đang dùng (hoặc đọc lỗi) thì False:
        người gọi lập bản mới, đường lập đọc lại và báo lỗi của tool đúng chỗ. Chỉ đọc (`get_roadmap` active, không hiện thẻ), không lưu
        gì."""
        res = await self.call_tool_retry("get_roadmap", {"which": "active"}, target="planner", emit=False)
        active = _roadmap_of(res.outcome)
        if active is None or active.status != "active":
            return False
        p = r.params
        await self.emit_roadmap_choice(r, (await self.resolve_date_spec(p.date_spec))[0] if p.date_spec is not None else None)
        return True

    async def on_roadmap_step_edit(self, r: IntentResult, question: str) -> None:
        """Đọc lộ trình ĐANG DÙNG (trang Lộ trình mở đúng bản này và có nút Sửa từng bước) và phát thẻ của nó; writer chỉ ra bước người
        dùng nói tới từ bản gọn các bước và nói sửa ở đâu. Không lưu gì, không nói là đã sửa. Writer không viết được (hết lượt gọi
        model, số không có căn cứ) thì một câu cố định không có số nói chỗ sửa."""
        res = await self.call_tool_retry(
            "get_roadmap",
            {"which": "active"},
            target="planner",
            compact=lambda o: compact_roadmap(o.payload or {}),
            block=roadmap_block,
        )
        if res.outcome.code == ErrorCode.ROADMAP_NOT_FOUND.value:
            await self.emit_fixed_text(notices.ROADMAP_EDIT_NO_ROADMAP)
            return
        if not res.outcome.ok or _roadmap_of(res.outcome) is None:
            self.tool_failure(res.outcome)
            return
        await self.ensure_jars()  # tên hũ thật cho bản gọn các bước; đọc hỏng thì giữ mã hũ
        names = {str(j["code"]): str(j["name"]) for j in self._jar_rows}
        facts = compact_roadmap_steps(res.outcome.payload or {}, names)
        facts["sua_trong_chat"] = False
        facts["cach_sua"] = notices.ROADMAP_EDIT_HOW
        if r.params.amount_vnd:
            facts["so_tien_moi_text"] = format_vnd(r.params.amount_vnd)
        said = len(self.assistant_parts)
        await self.write("roadmap_step_edit", question, facts)
        if len(self.assistant_parts) == said:
            await self.emit_fixed_text(notices.ROADMAP_EDIT_HOW)

    async def roadmap_base(self, latest: ToolOutcome) -> tuple[ToolOutcome, _RoadmapVersions]:
        """Bản gốc cho lần lập lại và các phiên bản liên quan, đọc TRƯỚC khi lưu.

        Lưu một bản mới làm bản `proposed` đang chờ bị bỏ (`discarded`, `app_save_roadmap` của migration 0052), nên phải biết bản đó
        để nói cho người dùng. Bản mới nhất không phải bản đang dùng (đang chờ chọn, hoặc đã bị bỏ hay bị thay) thì đọc bản đang
        dùng làm gốc như job sinh lại: lưu dựa trên một bản đã bỏ thì `save_roadmap` trả ROADMAP_VERSION_CONFLICT.
        """
        newest = _roadmap_of(latest)
        if newest is None:
            return latest, _RoadmapVersions()
        if newest.status == "active":
            return latest, _RoadmapVersions(active_version=newest.version)
        pending = newest if newest.status == "proposed" else None
        versions = _RoadmapVersions(
            pending_version=pending.version if pending else None,
            pending_reason=pending.reason.code if pending else None,
        )
        res = await self.call_tool_retry("get_roadmap", {"which": "active"}, target="planner", emit=False)
        active = _roadmap_of(res.outcome)
        if active is None or active.status != "active":
            return latest, versions
        return res.outcome, replace(versions, active_version=active.version)

    async def ask_goal_jar(self, r: IntentResult, deadline: date | None = None) -> bool:
        """Mục tiêu người dùng nêu chưa gắn được với hũ nào (router không trích hũ, hoặc chữ họ gõ khớp nhiều hũ): hỏi lại đúng một câu
        chọn hũ (khối `clarify`, chip là mọi hũ gắn được mục tiêu lộ trình, theo thứ tự trong ví) và kết thúc lượt. True nếu đã hỏi.
        `deadline`: hạn đã xác định (`goal_deadline`), nói lại trong câu hỏi.

        Không hỏi khi đọc hũ hỏng (lập lộ trình báo lỗi của tool) hoặc ví không có hũ nào gắn được mục tiêu (không có gì để chọn).
        Chat chưa có luồng thêm hũ (chip chỉ gửi chữ vào chat, không mở màn hình), nên không có chip "thêm hũ Mục tiêu"."""
        jars = await self.ensure_jars()
        if not jars.outcome.ok:
            return False
        match = resolve_jar(r.params.jar_text, self._jar_rows)
        if match.status not in ("empty", "ambiguous"):
            return False
        # Mọi hũ gắn được mục tiêu (hũ mục tiêu, hũ Dự phòng), theo thứ tự trong ví, không cắt bớt (T1, #39): số chip tối đa của khối
        # bằng số hũ người dùng tối đa của một ví.
        eligible = [j for j in self._jar_rows if _holds_roadmap_target(j) and j.get("name")]
        among = [j for j in eligible if j["code"] in match.candidates]
        rows = (among or eligible)[: B.CLARIFY_MAX_CHIPS]
        if not rows:
            return False
        chips = [ClarifyChipIn(label=str(j["name"])[:40], value=f"Hũ {j['name']}"[:80]) for j in rows]
        # Câu hỏi nói lại số tiền và hạn mã đã hiểu; lượt trả lời đọc lại đúng hai giá trị đó từ câu hỏi. Chip đi thẳng vào khối (trần
        # của khối), không qua `ClarifyRequest` (trần chip router được đặt).
        question = goal_jar_question(r.params.amount_vnd, deadline, before=self._goal_before)
        await self.emit_clarify(ClarifyRequest(slot="jar", question=question), r, chips=chips)
        return True

    async def goal_deadline(self, r: IntentResult) -> tuple[date | None, bool]:
        """Hạn của mục tiêu lộ trình (V1, #39): (ngày, đã hỏi lại hay chưa).

        Router viết hạn thành đặc tả (`date_spec`, cùng dạng với đầu vào tool `knowledge___resolve_date`); mã tính ngày bằng hàm tất định
        `yofina_core.dates.resolve_date` trong tiến trình (`resolve_date_spec`). Hàm là nguồn tính duy nhất nên không đối chiếu với cách
        đọc bằng mã. Cách đọc `date_text` bằng mã (`parse_goal_date`, chỉ khi đọc được TRỌN cụm) chỉ là đường lùi khi router không trả
        đặc tả. Đặc tả không tính được (sai dạng, ngày đã qua, năm Tết ngoài bảng, chưa khai ngày lương), hoặc router để trống mà câu có
        chữ chỉ hạn mã không đọc trọn được, thì hỏi đúng một câu (khối `clarify`; lời của phép tính đứng trước câu hỏi khi lỗi nói được
        cho người dùng; chip là ngày ứng viên nếu có) và kết thúc lượt. Cụm chỉ hạn mã đọc lại từ câu cũ trong lịch sử (router lượt này
        không nhắc lại) không dùng làm đường lùi: phần mã đọc được có thể đã mất chữ bổ nghĩa của người dùng."""
        p = r.params
        self._goal_before = None
        said = p.date_text.strip() if p.date_text and p.date_text.strip() else None
        if p.date_spec is None and said is None:
            return None, False
        failed, note, code = False, None, "unknown"  # đặc tả không tính được; lời nói cho người dùng vì sao hỏi lại; mã lý do cho log
        if p.date_spec is not None:
            resolved, error = await self.resolve_date_spec(p.date_spec)
            if resolved is not None and resolved.days_from_today > 0:
                log.info(json.dumps({"event": "goal_date", "source": "spec", "anchor": resolved.anchor, "date": resolved.date.isoformat()}))
                self._goal_before = _before_anchor(resolved)
                return resolved.date, False
            failed = True
            if resolved is not None:  # hạn phải sau hôm nay
                note, code = notices.GOAL_DATE_IS_TODAY.format(date=resolved.date.strftime("%d/%m/%Y")), "TODAY"
            else:
                assert error is not None
                code = error.code.value
                note = error.message if code in _DATE_ERRORS_SAID else None
        read = parse_goal_date(said, self.date_today(), whole=True) if said and not self._date_from_history else None
        if not failed and read is not None:
            log.info(json.dumps({"event": "goal_date", "source": "text", "date": read.isoformat()}))
            return read, False
        candidates = [read] if read is not None else []
        log.info(
            json.dumps(
                {
                    "event": "goal_date_unclear",
                    "source": code,
                    "candidates": [d.isoformat() for d in candidates],
                }
            )
        )
        question = f"{note} {GOAL_DATE_QUESTION}" if note else GOAL_DATE_QUESTION
        if len(question) > 200:
            question = GOAL_DATE_QUESTION
        await self.emit_clarify(ClarifyRequest(slot="date", question=question), r, chips=goal_date_chips(candidates))
        return None, True

    async def roadmap_user_goal(self, r: IntentResult) -> UserGoal | None:
        """Đổi mục tiêu router trích (amount_vnd, jar_text, date_text, date_spec) ra mã hũ và ngày ISO. Nhận hũ mục tiêu (`is_goal_jar`) và
        hũ Dự phòng (`buffer`: đích số dư, cần số tiền).

        Hạn chưa rõ thì hỏi hạn (`goal_deadline`); hũ chưa xác định thì hỏi hũ (`ask_goal_jar`); khi đã hỏi thì đặt `_goal_asked` và
        trả None (người gọi kết thúc lượt). Hũ không đặt được mục tiêu thì bỏ mục tiêu và nói rõ bằng một câu cố định (lộ trình vẫn
        lập). Không lưu gì vào hũ.
        """
        p = r.params
        if not _states_goal(p):
            return None
        jars = await self.ensure_jars()
        if not jars.outcome.ok:
            return None  # build_roadmap đọc lại hũ và báo lỗi của tool
        deadline, asked = await self.goal_deadline(r)
        if asked or await self.ask_goal_jar(r, deadline):
            self._goal_asked = True
            return None
        match = resolve_jar(p.jar_text, self._jar_rows)
        if match.status != "ok":
            note = (
                _GOAL_NO_JAR
                if match.status == "empty"
                else _GOAL_UNKNOWN_JAR.format(typed=(p.jar_text or "")[:40])
            )
            await self.emit_fixed_text(note)
            return None
        row = next(j for j in self._jar_rows if j["code"] == match.code)
        name = str(row["name"])
        # Hũ Dự phòng (`buffer`, BR-64) nhận đích số dư của lượt này như hũ mục tiêu (bộ tối ưu giữ vai đệm, không đọc hay ghi
        # goal_vnd của hũ), nên cần số tiền người dùng nói; hũ tiết kiệm cũ `purpose` NULL đi đường hũ mục tiêu như trước.
        buffer = row.get("kind") == "saving" and row.get("purpose") == "buffer"
        if not buffer and not is_goal_jar(row.get("kind"), row.get("purpose")):
            if row.get("kind") != "saving":
                await self.emit_fixed_text(_GOAL_NOT_SAVING.format(name=name))
                return None
            goal_jars = [
                str(j["name"]) for j in self._jar_rows if is_goal_jar(j.get("kind"), j.get("purpose"))
            ]
            await self.emit_fixed_text(
                _GOAL_USE_GOAL_JAR.format(name=name, goal_jars=", ".join(goal_jars))
                if goal_jars
                else _GOAL_ADD_GOAL_JAR.format(name=name)
            )
            return None
        if p.amount_vnd is None and (buffer or row.get("goal_vnd") is None):
            await self.emit_fixed_text(_GOAL_NO_AMOUNT.format(name=name))
            return None
        return UserGoal(
            jar=str(match.code),
            target_vnd=p.amount_vnd,
            target_date=deadline.isoformat() if deadline else None,
            target_before_date=self._goal_before.isoformat() if deadline and self._goal_before else None,
        )

    async def on_roadmap_missing(
        self,
        r: IntentResult,
        question: str,
        *,
        latest_outcome: ToolOutcome | None = None,
        user_goal: UserGoal | None = None,
    ) -> None:
        await self.generate_roadmap(
            "initial", question, latest_outcome=latest_outcome, user_goal=user_goal
        )

    async def generate_roadmap(
        self,
        reason_code: RoadmapReasonCode,
        question: str,
        *,
        behavior_flag_id: str | None = None,
        shock_id: str | None = None,
        latest_outcome: ToolOutcome | None = None,
        user_goal: UserGoal | None = None,
        versions: _RoadmapVersions | None = None,
    ) -> None:
        await self.ensure_llm()
        # Lượt lập lộ trình dùng trần tool call riêng: mỗi bước tốn một lượt check_suitability mỗi vòng (Lambda tất định, các bước
        # của một vòng chạy song song). Trần lượt gọi model giữ nguyên (TurnScope).
        if self.s.roadmap_max_tool_calls_per_turn > self.s.max_tool_calls_per_turn:
            self.s = replace(self.s, max_tool_calls_per_turn=self.s.roadmap_max_tool_calls_per_turn)
        # Lượt đã đọc hũ (đổi mục tiêu sang mã hũ): build_roadmap dùng lại lần đọc đó, không tốn thêm tool call.
        cached_jars = self._jars.outcome if self._jars is not None and self._jars.outcome.ok else None
        if cached_jars is not None:
            self.announce_jars()  # lần đọc ví im lặng trước router: lượt này dùng kết quả nên phát thẻ tool

        async def call(short_name: str, args: dict[str, Any], target: str) -> ToolOutcome:
            if short_name == "get_jar_balances" and cached_jars is not None:
                return cached_jars
            if self.tool_calls >= self.s.max_tool_calls_per_turn:
                return ToolOutcome(
                    self.s.tool(short_name, target=target), ToolKind.UNAVAILABLE,
                    code=ErrorCode.RATE_LIMITED.value, message=notices.GENERIC_ERROR_MESSAGE,
                )
            # Lưu có thể đã commit khi mất kết nối. Chỉ lõi xử lý retry khi có xung đột rõ ràng.
            res = await self.call_tool_retry(
                short_name, args, target=target, retry=short_name != "save_roadmap"
            )
            return res.outcome

        with contextlib.ExitStack() as spans:
            def on_stage(stage: JobStage, _progress: int) -> None:
                spans.close()
                spans.enter_context(self.step(f"roadmap_{stage}"))

            result = await build_roadmap(
                call, None if self.llm_down else self.llm, self.s, self.scope,
                reason_code=reason_code, behavior_flag_id=behavior_flag_id, shock_id=shock_id,
                on_stage=on_stage,
                # lần đọc hũ dùng lại không tính vào trần, nên ngân sách bước bằng lượt không đọc hũ trước
                tool_calls_left=self.s.max_tool_calls_per_turn - self.tool_calls + int(cached_jars is not None),
                latest_outcome=latest_outcome, user_goal=user_goal,
                advise=True,  # người tư vấn (luồng K): lập luận và kết luận trong chính lời gọi planner
                # C4: câu của người dùng (đã che PII; lượt trả lời câu hỏi lại thì kèm câu yêu cầu gốc) cho planner
                user_request=self.request_text or question,
            )
        self.suitability.extend(result.suitability)
        if result.model_error is not None:
            self.llm_failed(result.model_error)
        if result.model_budget_exhausted:
            self.degrade_if_no_model()
        if result.outcome is None:
            if self.degrade_code is not None:
                self.flush_degraded_notice(message_override=notices.ROADMAP_UNBUILDABLE)
            else:
                self.outcome, self.outcome_code = "error", ErrorCode.ROADMAP_INVALID.value
                title, message = notices.ROADMAP_UNBUILDABLE
                self.emit_notice(kind="error", code=self.outcome_code, title=title, message=message)
            return
        if not result.outcome.ok:
            self.tool_failure(result.outcome, empty_codes=_ROADMAP_EMPTY_CODES)
            return
        try:
            block = roadmap_block(result.outcome, self.trace_id)
        except ContractMismatch as exc:
            self.tool_failure(ToolOutcome(
                result.outcome.name, ToolKind.BAD_RESULT,
                code=ErrorCode.INTERNAL_ERROR.value, detail=str(exc),
            ))
            return
        self.verified = True
        await self.emit_advice(result.advice)  # lập luận của planner, trước thẻ lộ trình
        self.emit_block(block)
        versions_note = self.roadmap_versions_note(block.data, versions)
        # Lời kết dựng bằng mã từ dữ liệu khối: lượt lập thường đã dùng hết trần lượt gọi model (router + phác thảo + vòng sửa) nên
        # writer bị bỏ qua và trợ lý chỉ còn khối (Runtime v20). Dựng bằng mã thì luôn có, đúng số và không tốn lượt gọi model.
        goal = _user_goal_compact(user_goal, self._jar_rows) if user_goal is not None else None
        await self.emit_fixed_text(
            _roadmap_closing(block.data, versions_note.get("active_version"), goal)
        )

    async def emit_advice(self, advice: advisor.Advice | None) -> None:
        """Khối `reasoning` của một lượt (lập luận đã kiểm số và căn cứ): chữ của model nên qua Guardrail đầu ra trước; bị chặn thì
        bỏ cả lập luận, phần còn lại của lượt giữ nguyên."""
        if advice is None or advice.empty:
            return
        gr = await self.check_output("\n".join(advice.texts()))
        if gr is not None and gr.blocked:
            log.warning(json.dumps({"event": "advisor_reasoning_blocked"}))
            return
        advisor.emit(self, advice)

    def roadmap_versions_note(
        self, saved: B.RoadmapData, versions: _RoadmapVersions | None
    ) -> dict[str, Any]:
        """Nói rõ bản vừa lưu đứng ở đâu so với các phiên bản khác: khối `notice` (info) khi nó thay bản đề xuất đang chờ, và các
        trường cho câu trả lời (bản đang dùng, bản bị thay). Số phiên bản lấy từ get_roadmap đã đọc trước khi lưu."""
        if versions is None:
            return {}
        out: dict[str, Any] = {}
        if saved.status == "proposed" and versions.active_version is not None:
            out["active_version"] = versions.active_version
        old = versions.pending_version
        if old is None or saved.version <= old:
            return out
        reason = notices.ROADMAP_REASON_LABELS.get(versions.pending_reason or "", notices.ROADMAP_REASON_FALLBACK)
        out["replaced_proposal"] = {"version": old, "reason": reason}
        message = notices.ROADMAP_PROPOSAL_REPLACED.format(old=old, reason=reason)
        if "active_version" in out:
            message += " " + notices.ROADMAP_PROPOSED_NEXT.format(active=out["active_version"])
        self.emit_notice(
            kind="info",
            code="ROADMAP_PROPOSAL_REPLACED",
            title=notices.ROADMAP_PROPOSAL_REPLACED_TITLE,
            message=message,
        )
        return out

    # --- what-if và kiểm tra trước khi quẹt -------------------------------------------------
    async def infer_pay_jar(self, r: IntentResult) -> IntentResult:
        """Lượt chỉ đọc thiếu hũ trả (`clarify.lacks_pay_jar`): dùng hũ router chọn theo ý định (`spend_jar_code`), không có thì hũ suy từ
        loại chi router trích bằng quy tắc phân loại của ví (`clarify.infer_pay_jar`). Đã rõ thì trả ý định đã điền tên hũ (không hỏi);
        chưa rõ thì giữ nguyên ý định để hỏi như cũ, nhớ hũ ứng viên cho chip. Dùng lần đọc ví của lượt, không gọi model."""
        if (r.params.spend_jar_code is None and r.params.tx_type is None) or not lacks_pay_jar(r):
            return r
        jars = await self.ensure_jars()
        if not jars.outcome.ok:
            return r  # đọc hũ lỗi: để đường hỏi lại hoặc tool báo lỗi đúng chỗ của nó
        found = infer_pay_jar(r, self._jar_rows)
        self.inferred_jar, self._jar_candidates = found.inferred, found.candidates
        if found.inferred is not None:
            event = "pay_jar_inferred"
        elif found.result.params.jar_text and not lacks_pay_jar(found.result):
            event = "pay_jar_named"  # hũ router chọn là hũ người dùng tự nêu (`spend_jar_named`): đã rõ, không phải hũ suy
        else:
            event = "pay_jar_unclear"
        log.info(
            json.dumps(
                {
                    "event": event,
                    "source": found.inferred.source if found.inferred else None,
                    "spend_jar_code": r.params.spend_jar_code,
                    "tx_type": r.params.tx_type,
                    "jar": found.inferred.code if found.inferred else (r.params.spend_jar_code if event == "pay_jar_named" else None),
                    "candidates": list(found.candidates),
                }
            )
        )
        return found.result

    def note_inferred_jar(self, code: str | None, *, credit: bool | None = None) -> None:
        """Khối `notice` thông tin "Tính theo hũ X" khi lượt tính theo đúng hũ mã đã chọn (một lần mỗi lượt): người dùng thấy hũ nào
        được dùng; chip chọn hũ khác và (ví có hạn mức Trả sau) chip tính bằng Trả sau (V4). Hũ được dùng khác hũ đã chọn
        (Orchestrator chọn hũ khác) thì không nói, để thông báo không sai với số liệu. `credit`: ví có hạn mức (None: theo các tool đã
        đọc ở lượt, `has_credit_line`)."""
        block = self.inferred_jar_notice(code, credit=self.has_credit_line() if credit is None else credit)
        if block is not None:
            self.emit_block(block)

    def inferred_jar_notice(self, code: str | None, *, credit: bool) -> B.NoticeBlock | None:
        """Khối của `note_inferred_jar` (chưa phát), hoặc None khi không cần nói. Đánh dấu đã nói."""
        inferred = self.inferred_jar
        if inferred is None or code != inferred.code or self._inferred_noticed:
            return None
        self._inferred_noticed = True
        if inferred.tx_type is None:
            message = notices.INFERRED_JAR_MESSAGE_INTENT.format(name=inferred.name)
        else:
            label = ROUTER_TX_TYPES.get(inferred.tx_type, inferred.tx_type)
            message = notices.INFERRED_JAR_MESSAGE.format(name=inferred.name, label=label)
        prompts = NOTICE_CHIP_PROMPTS["what_if" if self.intent == "what_if" else "affordability"]
        kinds = ("choose", "credit") if credit else ("choose",)
        suggestions = [{"id": f"pay_{k}", "label": NOTICE_CHIP_LABELS[k], "prompt": prompts[k]} for k in kinds]
        return B.build_notice(
            kind="info",
            title=notices.INFERRED_JAR_TITLE.format(name=inferred.name)[:80],
            message=message[:280],
            trace_id=self.trace_id,
            source_tool="agent",
            as_of=self.d.now(),
            app_date=self.block_app_date(),
            code=notices.INFERRED_JAR_CODE,
            suggestions=suggestions,
        )

    def has_credit_line(self) -> bool:
        """Ví có hạn mức Trả sau, theo các tool đã đọc ở lượt (`get_obligations` có `credit_line`, kiểm tra trước khi chi có `credit`).
        Không đọc thêm tool nào: chưa đọc thì False (không có chip Trả sau)."""
        for o in self.tool_log:
            data = (o.payload or {}).get("data") if o.ok else None
            if isinstance(data, Mapping) and (data.get("credit_line") or data.get("credit")):
                return True
        return False

    async def on_what_if(self, r: IntentResult, question: str) -> None:
        self.whatif = await run_what_if(self, r, question, self.history)
        if self.whatif.spec is not None or self.whatif.handled:
            return
        # Không dựng được kịch bản (model hỏng và kiểu kịch bản không có đường dựng bằng mã): món mua thì vẫn cho thẻ kiểm tra tất định
        # (cùng số với POST /affordability), không thì nói thật là chưa dựng được.
        if r.params.amount_vnd and r.params.scenario_kind in (None, "one_time_purchase", "bnpl_purchase"):
            await self.on_affordability(r, question)
            return
        t, m = notices.SCENARIO_UNBUILDABLE
        self.emit_notice(kind="error", code=ErrorCode.SCENARIO_INVALID.value, title=t, message=m)

    async def spend_date(self, p: IntentParams) -> date | None:
        """Ngày chi của khoản người dùng hỏi (#39, câu b sau Runtime v33): router viết thời điểm chi thành đặc tả (`date_spec`), mã tính
        ngày bằng `resolve_date_spec` như hạn của mục tiêu lộ trình. Chỉ ngày SAU hôm nay mô phỏng mới là ngày chi (engine nhận `date`
        và từ chối ngày đã qua); không có đặc tả, đặc tả không tính được hoặc rơi vào hôm nay thì None: kiểm tra như chi hôm nay."""
        if p.date_spec is None:
            return None
        resolved, error = await self.resolve_date_spec(p.date_spec)
        when = resolved.date if resolved is not None and resolved.days_from_today > 0 else None
        log.info(
            json.dumps(
                {
                    "event": "spend_date",
                    "anchor": p.date_spec.get("anchor"),
                    "date": when.isoformat() if when else None,
                    "error": error.code.value if error is not None else None,
                },
                ensure_ascii=False,
            )
        )
        return when

    async def on_affordability(self, r: IntentResult, question: str) -> None:
        """F3 trong chat: `affordability_check` -> khối `affordability_card` NGAY -> model nhỏ viết 2 câu trong thời hạn (lỗi/quá hạn: bỏ lời)."""
        p = r.params
        args: dict[str, Any] = {"amount_vnd": p.amount_vnd}
        if p.funding:
            args["funding_source"] = p.funding
        if p.label:
            args["label"] = p.label[:60]
        if p.jar_text:
            jars = await self.ensure_jars()
            if jars.outcome.ok and (m := resolve_jar(p.jar_text, self._jar_rows)).status == "ok":
                args["jar"] = m.code
        if (spend_on := await self.spend_date(p)) is not None:
            args["date"] = spend_on.isoformat()

        def card(outcome: ToolOutcome, trace_id: str) -> list[Any]:
            # "Tính theo hũ X" (hũ mã đã suy) đứng trước thẻ; chip Trả sau chỉ khi ví có hạn mức (thẻ có phần Trả sau)
            data = (outcome.payload or {}).get("data") or {}
            notice = self.inferred_jar_notice(args.get("jar"), credit=bool(data.get("credit")))
            return [*([notice] if notice is not None else []), affordability_block(outcome, trace_id)]

        res = await self.call_tool_retry(
            "affordability_check",
            args,
            target="forecast",
            compact=lambda o: compact_affordability(o.payload or {}),
            block=card,
        )
        if "pay_jar" not in args and asks_pay_jar(res.outcome):
            # Trả sau trên ví không có hũ loại nghĩa vụ: hỏi hũ trả rồi kiểm lại với pay_jar (như khai nghĩa vụ)
            code = await self.pay_jar_or_ask(r)
            if code is None:
                return
            args["pay_jar"] = code
            res = await self.call_tool_retry(
                "affordability_check",
                args,
                target="forecast",
                compact=lambda o: compact_affordability(o.payload or {}),
                block=affordability_block,
            )
        if not res.outcome.ok:
            self.tool_failure(res.outcome)
            return
        assert res.compact is not None
        data = (res.outcome.payload or {}).get("data") or {}
        self.note_basis(data.get("basis"))
        compact = dict(res.compact)
        if fx := self.compact_of("get_exchange_rate"):  # khoản chi người dùng nói bằng ngoại tệ (fx_chat)
            compact["exchange_rate"] = fx
        await self.write_buffered(
            "affordability",
            question,
            compact,
            timeout=self.s.affordability_text_timeout_seconds,
            max_tokens=self.s.affordability_text_max_tokens,
        )

    # --- khai báo hồ sơ ---------------------------------------------------------------------
    async def on_profile_update(self, r: IntentResult, question: str) -> None:
        """Xem trước thay đổi hồ sơ hoặc đề xuất cách chia lương cho khoản biết trước."""
        p = r.params
        if is_known_item_update(p):
            await self.on_known_item(r, question)
            return
        args: dict[str, Any] = {}
        if p.salary_vnd:
            args["monthly_salary_vnd"] = p.salary_vnd
        if p.payday_day:
            args["payday_day"] = p.payday_day
        if p.obligation_name:
            obl: dict[str, Any] = {"op": "upsert", "name": p.obligation_name, "amount_vnd": p.amount_vnd, "cycle": "monthly"}
            if p.due_day:
                obl["due_day"] = p.due_day
            existing = await self.call_tool_retry("get_obligations", {}, compact=lambda o: compact_obligations(o.payload or {}))
            match = _match_obligation(p.obligation_name, existing.outcome.payload) if existing.outcome.ok else None
            if match is not None:
                obl["obligation_id"] = match["id"]  # sửa khoản đã có, không tạo trùng
            elif p.obligation_kind is not None:
                obl["kind"] = p.obligation_kind
            else:
                await self.emit_clarify(_kind_question(), r)
                return
            args["obligation"] = obl
        res = await self.call_tool_retry(
            "update_profile", args, compact=lambda o: compact_confirm_action((o.payload or {})["data"]), block=confirm_action_block
        )
        o = res.outcome
        if "obligation" in args and "pay_jar" not in args["obligation"] and asks_pay_jar(o):
            # Ví không có hũ loại nghĩa vụ: server không có hũ trả mặc định. Hỏi hũ trả (chip là hũ thật); lượt trả lời
            # mang tên hũ ở jar_text thì gọi lại với pay_jar.
            code = await self.pay_jar_or_ask(r)
            if code is None:
                return
            args["obligation"] = {**args["obligation"], "pay_jar": code}
            res = await self.call_tool_retry(
                "update_profile", args, compact=lambda o: compact_confirm_action((o.payload or {})["data"]), block=confirm_action_block
            )
            o = res.outcome
        if o.kind is ToolKind.NEEDS_CONFIRMATION and res.compact is not None:
            await self.write("confirm_action", question, res.compact)
        elif o.kind is ToolKind.OK:
            log.error(json.dumps({"event": "write_ok_without_token", "tool": o.name}))
            self.emit_notice(
                kind="error",
                code=ErrorCode.INTERNAL_ERROR.value,
                title=notices.DEFAULT_ERROR_TITLE,
                message=notices.GENERIC_ERROR_MESSAGE,
            )
        else:
            self.tool_failure(o)

    async def on_known_item(self, r: IntentResult, question: str) -> None:
        """Đọc đề xuất chia lương và chuyển bản xem trước save_jars tới frontend."""
        p = r.params
        assert p.known_item_name and p.amount_vnd is not None and p.date_spec is not None
        self.scope.max_calls = min(self.s.max_model_calls_per_turn, 2)
        resolved, error = await self.resolve_date_spec(p.date_spec)
        today = resolved.today if resolved else self.date_today()
        day = resolved.date if resolved else (error.resolved_date if error else None)
        if day is None:
            await self.emit_clarify(ClarifyRequest(slot="date", question=notices.KNOWN_ITEM_QUESTIONS["date"]), r)
            return
        latest, _ = add_months(today, 12)
        if day <= today:
            question_date = known_item_date_retry_question(day, today, latest)
            await self.emit_clarify(ClarifyRequest(slot="date", question=question_date), r)
            return
        item = {"name": p.known_item_name, "amount_vnd": p.amount_vnd, "needed_date": day.isoformat()}

        def card(outcome: ToolOutcome, trace_id: str) -> list[B.ConfirmActionBlock]:
            payload = outcome.payload or {}
            data = payload["data"]
            if data["status"] != "proposed":
                return []
            block = confirm_action_block(replace(outcome, payload={**payload, "data": data["confirm"]}), trace_id)
            if block.data.tool != "save_jars":
                raise ContractMismatch("Đề xuất Quỹ dồn phải xác nhận save_jars")
            return [block]

        res = await self.call_tool_retry(
            "propose_jar_split",
            {"sinking_items": [item]},
            block=card,
            compact=lambda o: compact_known_item_split(o.payload or {}, p.known_item_name),
        )
        o = res.outcome
        if o.ok and res.compact is not None:
            said = len(self.assistant_parts)
            await self.write("known_item_split", question, res.compact)
            status = res.compact["status"]
            if len(self.assistant_parts) == said and status != "proposed":
                if status == "infeasible":
                    reasons = "; ".join(res.compact["reasons"])
                    detail = f": {reasons.rstrip('.')}" if reasons else ""
                    await self.emit_fixed_text(f"Chưa xếp được khoản này vào cách chia lương{detail}.")
                    self.emit_block(
                        B.build_suggestions(
                            context="after_answer",
                            items=[{"id": "roadmap", "label": "Lập lộ trình", "prompt": "Lập lộ trình mới"}],
                            trace_id=self.trace_id,
                            source_tool="agent",
                            as_of=self.d.now(),
                            app_date=self.block_app_date(),
                        )
                    )
                else:
                    await self.emit_fixed_text(notices.KNOWN_ITEM_SPLIT_FALLBACK[status])
        elif o.kind is ToolKind.TOOL_ERROR and o.code == ErrorCode.PARAMS_INVALID.value and (
            o.error_field == "needed_date"
            or (o.error_field is None and day > latest)
        ):
            # Ledger kiểm cửa sổ hạn. Kết quả cũ không có field, chỉ dùng hạn để phân biệt sau khi tool từ chối.
            question_date = known_item_date_retry_question(day, today, latest)
            await self.emit_clarify(ClarifyRequest(slot="date", question=question_date), r)
        else:
            self.tool_failure(o, empty_codes=_ROADMAP_EMPTY_CODES)

    async def pay_jar_or_ask(self, r: IntentResult) -> str | None:
        """Hũ trả khi tool báo thiếu hũ trả (`asks_pay_jar`): mã hũ người dùng nêu ở `jar_text` (lượt trả lời câu hỏi hũ trả), không
        nêu được thì phát khối `clarify` hỏi hũ trả (chip là hũ thật) và trả None (lượt kết thúc). Không gọi model."""
        jars = await self.ensure_jars()
        if jars.outcome.ok:
            choice = resolve_jar(r.params.jar_text, self._jar_rows)
            if choice.status == "ok" and choice.code is not None:
                return choice.code
        await self.emit_clarify(ClarifyRequest(slot="jar", question=notices.CLARIFY["pay_jar"]["question"]), r)
        return None

    # --- chuyển hũ --------------------------------------------------------------------------
    async def on_move(self, r: IntentResult, question: str) -> None:
        p = r.params
        jars = await self.ensure_jars()
        if not jars.outcome.ok:
            self.tool_failure(jars.outcome)
            return
        src = resolve_jar(p.from_jar_text, self._jar_rows)
        dst = resolve_jar(p.to_jar_text, self._jar_rows)
        for label, text, match in (
            ("hũ nguồn", p.from_jar_text, src),
            ("hũ đích", p.to_jar_text, dst),
        ):
            if match.status != "ok":
                await self.ask_which_jar(label, text or "", match, question)
                return
        if src.code == dst.code:
            await self.ask_which_jar(
                "hai hũ khác nhau (hũ nguồn và hũ đích đang trùng)", "", JarMatch("none"), question
            )
            return
        assert p.amount_vnd is not None
        res = await self.call_tool_retry(
            "move_between_jars",
            {"from_jar": src.code, "to_jar": dst.code, "amount_vnd": p.amount_vnd},
            compact=lambda o: compact_confirm((o.payload or {})["data"]),
            block=confirm_block,
        )
        o = res.outcome
        if o.kind is ToolKind.NEEDS_CONFIRMATION and res.compact is not None:
            await self.write("confirm_move", question, res.compact)
        elif o.kind is ToolKind.OK:
            # Hợp đồng: không có confirm_token thì tool không được ghi. Kết quả OK nghĩa là lỗi nghiêm trọng.
            log.error(json.dumps({"event": "move_ok_without_token", "tool": o.name}))
            self.emit_notice(
                kind="error",
                code=ErrorCode.INTERNAL_ERROR.value,
                title=notices.DEFAULT_ERROR_TITLE,
                message=notices.GENERIC_ERROR_MESSAGE,
            )
        else:
            if o.code == ErrorCode.INSUFFICIENT_FUNDS.value:
                if await self.ask_move_short(r, str(src.code), str(dst.code), p.amount_vnd):
                    return
                self.emit_jars_block()
            self.tool_failure(o)

    async def ask_move_short(self, r: IntentResult, src_code: str, dst_code: str, amount: int) -> bool:
        """Hũ nguồn không đủ tiền cho lần chuyển (#39): hiện thẻ số dư rồi hỏi lại đúng một câu nêu số dư THẬT của hũ nguồn (lần đọc ví
        của lượt này), số người dùng muốn chuyển và hũ đích; còn tiền thì chip chuyển đúng số dư hiện có (vẫn qua thẻ xác nhận như mọi
        lần chuyển). True nếu đã hỏi. Số dư đọc ở lượt này không giải thích được lỗi (hũ đủ tiền: số dư vừa đổi; không đọc được) thì
        False: người gọi báo lỗi bằng lời tiếng Việt của tool. Câu và chip dựng bằng mã, không gọi model."""
        rows = {str(j.get("code")): j for j in self._jar_rows}
        src, dst = rows.get(src_code), rows.get(dst_code)
        balance = (src or {}).get("balance_vnd")
        if src is None or dst is None or not isinstance(balance, int) or isinstance(balance, bool) or balance >= amount:
            return False
        names = {"src": str(src.get("name") or src_code), "dst": str(dst.get("name") or dst_code)}
        texts = {**names, "balance": format_vnd(max(balance, 0)), "amount": format_vnd(amount)}
        self.emit_jars_block()
        if balance > 0:
            value = notices.MOVE_PARTIAL_CHIP_VALUE.format(amount=texts["balance"], **names)
            chip = ClarifyChipIn(
                label=notices.MOVE_PARTIAL_CHIP_LABEL.format(amount=texts["balance"])[:40],
                value=value if len(value) <= 80 else None,
            )
            req = ClarifyRequest(slot="amount", question=notices.MOVE_SHORT_QUESTION.format(**texts)[:200])
            await self.emit_clarify(req, r, chips=[chip])
        else:
            req = ClarifyRequest(slot="other", question=notices.MOVE_EMPTY_QUESTION.format(**texts)[:200])
            await self.emit_clarify(req, r, chips=[])
        log.info(json.dumps({"event": "move_short_asked", "partial": balance > 0}))
        return True

    # --- ngoài phạm vi và xã giao -----------------------------------------------------------
    async def on_out_of_scope(self, r: IntentResult, question: str) -> None:
        """`notice` (giới hạn) + `suggestions` (việc làm được). Không có câu do model viết: lời từ chối là chuỗi sản phẩm, không thể lọt mã chứng khoán.

        Ngoại lệ: router xếp ngoài phạm vi nhưng vẫn trích được dấu hiệu chi tiêu của chính người dùng (số tiền, món, loại mua) và Guardrail
        KHÔNG chặn: có thể router hiểu nhầm (lỗi thật 23/11: "đi du lịch 5 triệu" sau chuỗi câu khác). Khi đó hỏi xác nhận một câu kèm chip
        thay vì từ chối cứng; câu ngoài phạm vi thật (cổ phiếu, vay, dữ liệu người khác) router không trích tham số chi tiêu nên vẫn bị từ chối.
        """
        if self.guardrail_reason is None and (req := spending_confirm_request(r)) is not None:
            await self.emit_clarify(req, r)
            return
        title, message = notices.OUT_OF_SCOPE
        self.emit_notice(kind="out_of_scope", code=None, title=title, message=message)
        self.emit_block(
            B.build_suggestions(
                context="out_of_scope",
                title=notices.SUGGESTIONS_TITLE,
                can_do=list(notices.CAN_DO),
                cannot_do=list(notices.CANNOT_DO),
                items=list(notices.SUGGESTION_ITEMS),
                trace_id=self.trace_id,
                source_tool="agent",
                as_of=self.d.now(),
                app_date=self.block_app_date(),
            )
        )

    async def on_chitchat(self, r: IntentResult, question: str) -> None:
        """Lời của router chỉ được phát khi mọi số trong đó có căn cứ (câu hỏi, lời người dùng và dòng "Ứng dụng" của lịch sử; lời của
        Yofina các lượt trước không phải căn cứ, `router._without_ungrounded_text`) và qua Guardrail; không thì writer viết từ dữ kiện."""
        if r.reply:
            ok = NumericGrounding.check(
                {"reply": r.reply}, Allowed.from_payloads([], [question, *self.history_basis])
            ).ok
            gr = await self.check_output(r.reply) if ok else None
            if ok and not (gr is not None and gr.blocked):
                await self.emit_fixed_text(r.reply)
                return
        await self.write("chitchat", question, {"viec_lam_duoc": list(notices.CAN_DO)})

    # --- hỏi lại ----------------------------------------------------------------------------
    async def jar_chips(self) -> list[ClarifyChipIn]:
        """Chip là MỌI hũ CÓ THẬT của người dùng (không có dữ liệu hũ thì không chip, không bịa), theo thứ tự trong ví; hũ ứng viên
        ngang nhau của lần suy hũ trả (nếu có) đứng đầu. Không cắt bớt (#39: ví 8 hũ từng chỉ có 6 chip, mất Du lịch và Đầu tư): số
        chip tối đa của khối bằng số hũ người dùng tối đa của một ví (`CLARIFY_MAX_CHIPS`)."""
        jars = await self.ensure_jars()
        if not jars.outcome.ok:
            return []
        first = {code: i for i, code in enumerate(self._jar_candidates)}
        rows = sorted((j for j in self._jar_rows if j.get("name")), key=lambda j: first.get(j["code"], len(first)))
        return [
            ClarifyChipIn(label=str(j["name"])[:40], value=f"Hũ {j['name']}"[:80])
            for j in rows[: B.CLARIFY_MAX_CHIPS]
        ]

    async def unknown_jar_clarify(self, r: IntentResult) -> ClarifyRequest | None:
        """Tên hũ người dùng gõ mà không khớp hũ nào (hoặc khớp nhiều hũ): hỏi lại đúng một câu kèm chip hũ thật,
        thay vì lặng lẽ bỏ tên đó và đoán (F3). `move` và `lookup` đã có đường hỏi lại riêng (`ask_which_jar`)."""
        if r.intent not in ("affordability", "what_if"):
            return None
        p = r.params
        typed = [t for t in (p.jar_text, p.from_jar_text, p.to_jar_text) if t]
        if not typed:
            return None
        jars = await self.ensure_jars()
        if not jars.outcome.ok:
            return None  # lỗi đọc hũ: để tool lỗi báo đúng chỗ của nó
        bad = next((t for t in typed if resolve_jar(t, self._jar_rows).status != "ok"), None)
        if bad is None:
            return None
        name = bad.replace("?", " ").strip()[:40]
        question = notices.UNKNOWN_JAR_QUESTION.format(name=name) if name else notices.UNKNOWN_JAR_QUESTION_NO_NAME
        return ClarifyRequest(slot="jar", question=question)  # chip là mọi hũ thật: `emit_clarify` điền (`jar_chips`)

    async def emit_clarify(
        self, req: ClarifyRequest, r: IntentResult, *, chips: Sequence[ClarifyChipIn] | None = None
    ) -> None:
        """Khối `clarify` đúng một câu hỏi kèm chip; kết thúc lượt (lượt sau người dùng trả lời, router ghép với câu trước). `chips`: chip
        mã dựng sẵn (tới trần của khối), thay cho chip của `req`."""
        question = req.question
        p = r.params
        if r.intent == "what_if" and question_kind(question) in self.asked_kinds:
            # chốt điểm phát (chỉ what_if): loại câu hỏi này đã có trong chuỗi chưa hoàn tất thì không phát lại, báo lại chỗ cần chọn
            title, message = notices.REPEATED_CLARIFY
            self.emit_notice(kind="error", code=ErrorCode.PARAMS_INVALID.value, title=title, message=message)
            return
        if r.intent == "profile_update" and is_known_item_update(p) and req.slot in notices.KNOWN_ITEM_QUESTIONS:
            deadline = None
            if req.slot != "date" and p.date_spec is not None:
                resolved, _ = await self.resolve_date_spec(p.date_spec)
                if resolved is not None and resolved.days_from_today > 0:
                    deadline = resolved.date
            question = known_item_question(p, req.slot, deadline, question=req.question)
        chips = [_readable_amount_chip(c) for c in (req.chips if chips is None else chips)]
        if req.slot == "jar" and not chips:
            chips = await self.jar_chips()  # hỏi hũ nào thì chip là các hũ thật
            if req.question == PAY_QUESTION and len(chips) < B.CLARIFY_MAX_CHIPS:
                chips.append(CREDIT_CHIP)  # hũ trả của khoản chi ở lượt chỉ đọc: mọi hũ cộng Trả sau (V4)
        self.emit_block(
            B.build_clarify(
                question=question,
                slot=req.slot,
                chips=[
                    {"id": f"c{i + 1}", "label": c.label, "value": c.value or c.label}
                    for i, c in enumerate(chips)
                ],
                trace_id=self.trace_id,
                source_tool="agent",
                as_of=self.d.now(),
                app_date=self.block_app_date(),
                pending_intent=r.intent if r.intent in PENDING_INTENTS else None,
                allow_free_text=True,
            )
        )

    async def ask_which_jar(self, label: str, typed: str, match: JarMatch, question: str) -> None:
        """Không ánh xạ được tên hũ: hiện số dư các hũ thật của người dùng và hỏi lại."""
        self.emit_jars_block()
        names = {j["code"]: j["name"] for j in self._jar_rows}
        facts = {
            "van_de": f"Chưa xác định được {label}" + (f" từ chữ '{typed}'" if typed else ""),
            "cac_hu_hien_co": list(names.values()),
            "co_the_la": [names[c] for c in match.candidates if c in names],
        }
        await self.write("clarify", question, facts)


def _with_may_run_out(overview: Mapping[str, Any], compacts: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Tách hũ thưa hụt (#25: bản gọn có `runout.may_run_out_before_payday`, không có ngày cạn) khỏi nhóm sát của
    `compact_forecast_overview` thành nhóm riêng `may_run_out_before_payday` (tên hũ, theo thứ tự hiển thị): hũ có thể cạn trước
    ngày lương không phải hũ chỉ sát số dư."""
    may = [str(c["jar"]) for c in compacts if (c.get("runout") or {}).get("may_run_out_before_payday")]
    return {**overview, "tight": [n for n in overview.get("tight") or [] if n not in may], "may_run_out_before_payday": may}


def forecast_overview_text(overview: Mapping[str, Any], *, chart_jar: str | None = None) -> str:
    """Câu trả lời "hũ nào sắp cạn?" dựng bằng mã từ `compact_forecast_overview` đã qua `_with_may_run_out` (chỉ chép tên hũ, ngày
    và số ngày của tool).

    Hũ có thể cạn trước ngày lương (`may_run_out_before_payday`, hũ thưa hụt) thì không mở đầu "Chưa hũ nào…" dù không hũ nào có ngày
    cạn trước kỳ lương."""
    payday = (overview.get("payday") or {}).get("date_text")
    runout = list(overview.get("runout_before_payday") or [])
    may = list(overview.get("may_run_out_before_payday") or [])
    tight = list(overview.get("tight") or [])
    parts: list[str] = []
    if len(runout) == 1:
        r = runout[0]
        parts.append(
            notices.FORECAST_OVERVIEW_ONE.format(
                jar=r["jar"], date=r["date_text"], days=r["days_before_payday"], payday=payday
            )
        )
    elif runout:
        items = ", ".join(notices.FORECAST_OVERVIEW_ITEM.format(jar=r["jar"], date=r["date_text"]) for r in runout)
        parts.append(notices.FORECAST_OVERVIEW_MANY.format(payday=payday, count=len(runout), items=items))
    elif not may:
        parts.append(
            notices.FORECAST_OVERVIEW_NONE.format(payday=payday) if payday else notices.FORECAST_OVERVIEW_NONE_NO_PAYDAY
        )
    if may:
        parts.append(notices.FORECAST_OVERVIEW_MAY_RUN_OUT.format(names=", ".join(may)))
    if tight:
        parts.append(notices.FORECAST_OVERVIEW_TIGHT.format(names=", ".join(tight)))
    if overview.get("enough") and (runout or may or tight):
        parts.append(notices.FORECAST_OVERVIEW_REST_OK)
    if overview.get("unavailable"):
        parts.append(notices.FORECAST_OVERVIEW_UNAVAILABLE.format(names=", ".join(overview["unavailable"])))
    if chart_jar and (len(runout) > 1 or (not runout and (may or tight))):
        parts.append(notices.FORECAST_OVERVIEW_CHART.format(jar=chart_jar))
    return " ".join(parts)


def _forecast_basis(payload: Mapping[str, Any] | None) -> dict[str, Any] | None:
    """`ForecastBasis` từ kết quả `get_forecast` (cùng trường với khối what-if)."""
    d = (payload or {}).get("data")
    if not d:
        return None
    return {
        "confidence_band": d["confidence_band"],
        "is_initial_estimate": d["is_initial_estimate"],
        "history_days": d["history_days"],
        "coverage": d["coverage"],
        "stale": d["stale"],
    }


# --- mục tiêu người dùng nói khi lập lộ trình (chỉ handler roadmap dùng) -----------------------------
_GOAL_NO_JAR = "Bạn chưa nói mục tiêu này thuộc hũ nào nên mình lập lộ trình theo các mục tiêu đã khai ở hũ."
_GOAL_UNKNOWN_JAR = "Mình chưa tìm thấy hũ “{typed}” nên lập lộ trình theo các mục tiêu đã khai ở hũ."
_GOAL_NOT_SAVING = (
    "Hũ {name} không phải hũ tiết kiệm nên mình không đặt mục tiêu này cho hũ đó. "
    "Lộ trình bên dưới dùng các mục tiêu đã khai ở hũ tiết kiệm."
)
#: hũ tiết kiệm nhưng mục đích không phải mục tiêu (Quỹ dồn, Tích lũy dài hạn): nói đúng tình huống, chỉ chỗ đặt mục tiêu
_GOAL_USE_GOAL_JAR = "Hũ {name} không đặt mục tiêu được. Bạn đặt mục tiêu này ở hũ {goal_jars} nhé."
_GOAL_ADD_GOAL_JAR = "Hũ {name} không đặt mục tiêu được. Thêm hũ Mục tiêu ở màn Thêm hoặc sửa hũ để đặt mục tiêu này."
_GOAL_NO_AMOUNT = "Hũ {name} chưa có số tiền mục tiêu nên mình chưa đặt hạn này. Bạn cho mình biết số tiền muốn gom nhé."
#: Mã lỗi của phép tính ngày mà lời của nó (`DateResolveError.message`, cùng lời tool `knowledge___resolve_date` trả) nói được cho người
#: dùng trước câu hỏi hạn: ngày đã qua (kèm ngày đã tính), năm Tết ngoài bảng (kèm các năm có), chưa khai ngày lương. Đặc tả sai dạng
#: (PARAMS_INVALID) là lỗi của router: chỉ hỏi hạn. Hàm tính ngày là nguồn tính duy nhất nên không còn phép đối chiếu với cách đọc bằng
#: mã (bỏ ngưỡng lệch 7 ngày của V1 bản đầu).
_DATE_ERRORS_SAID = frozenset(
    {ErrorCode.DATE_IN_PAST.value, ErrorCode.LUNAR_YEAR_UNSUPPORTED.value, ErrorCode.PROFILE_INCOMPLETE.value}
)


def _states_goal(p: IntentParams) -> bool:
    """Câu lộ trình có nêu mục tiêu (số tiền hoặc hạn)."""
    return p.amount_vnd is not None or bool(p.date_text and p.date_text.strip()) or p.date_spec is not None


def _asked_goal_facts(p: IntentParams) -> dict[str, Any]:
    """Mục tiêu người dùng nêu trong câu XEM lộ trình, làm dữ kiện cho writer: số tiền (đã định dạng) và cụm chỉ hạn đúng chữ họ gõ.

    Số tiền có thêm dạng ngắn ("20 triệu", `format_vnd_short`) khi dạng đó đúng bằng số người dùng nói (#39): người dùng gõ "20 triệu"
    thì writer nói lại "20 triệu", và bộ kiểm số của việc lộ trình (`has_ungrounded_numbers`) so từng con số theo đúng dạng có trong dữ
    kiện, nên thiếu dạng này thì lời bị bỏ. Dạng ngắn làm tròn khác số người dùng nói ("20,6 triệu" cho 20.550.000 ₫) thì không đưa."""
    out: dict[str, Any] = {}
    if p.amount_vnd is not None:
        out["so_tien_text"] = format_vnd(p.amount_vnd)
        short = format_vnd_short(p.amount_vnd)
        if parse_amount_vnd(short) == p.amount_vnd:
            out["so_tien_short_text"] = short
    if p.date_text and p.date_text.strip():
        out["han_nguoi_dung_noi"] = p.date_text.strip()[:40]
    return out


def _goal_in_version(p: IntentParams, resolved: ResolvedDate | None, payload: Mapping[str, Any] | None) -> bool:
    """Mục tiêu người dùng hỏi trong câu xem lộ trình có trong bản vừa đọc không: một mục tiêu của bản (`goals`) cùng số tiền đích (khi
    người dùng nêu số tiền) và cùng hạn (khi hạn đã tính được). So dữ kiện có cấu trúc, không đọc chữ. False thì bản chưa có phép tính kịp
    hay không cho mục tiêu đó (#39, câu e ở hội thoại mới sau Runtime v33: writer đã tự đặt lý do "chưa có hạn cụ thể")."""
    goals = ((payload or {}).get("data") or {}).get("goals") or []
    want_date = resolved.date.isoformat() if resolved is not None else None
    if p.amount_vnd is None and want_date is None:
        return False
    for g in goals:
        if not isinstance(g, Mapping):
            continue
        if p.amount_vnd is not None and g.get("target_vnd") != p.amount_vnd:
            continue
        if want_date is not None and g.get("target_date") != want_date:
            continue
        return True
    return False


def _holds_roadmap_target(jar: Mapping[str, Any]) -> bool:
    """Hũ người dùng có thể gắn mục tiêu lộ trình vào (chip của câu hỏi chọn hũ): hũ mục tiêu (BR-67, cả hũ tiết kiệm cũ `purpose`
    NULL) và hũ Dự phòng (BR-64, đích số dư của lượt lập: bộ tối ưu giữ vai đệm, không ghi gì vào hũ)."""
    kind, purpose = jar.get("kind"), jar.get("purpose")
    return isinstance(kind, str) and (is_goal_jar(kind, purpose) or is_buffer_jar(kind, purpose, jar.get("goal_vnd")))


@dataclass(frozen=True)
class _RoadmapVersions:
    """Các phiên bản đọc trước khi lưu bản lập lại: bản đang dùng và bản đề xuất đang chờ (sẽ bị bỏ khi lưu bản mới)."""

    active_version: int | None = None
    pending_version: int | None = None
    pending_reason: str | None = None


def _roadmap_of(outcome: ToolOutcome) -> Roadmap | None:
    if not outcome.ok:
        return None
    try:
        return Roadmap.model_validate((outcome.payload or {}).get("data"))
    except ValueError:
        return None


def _before_anchor(resolved: ResolvedDate | None) -> date | None:
    """Mốc mà hạn đứng liền trước (`before` của đặc tả hạn): ngày của mốc đã dùng (`anchor_date`) khi đặc tả không có độ lệch; có độ
    lệch thì là ngày tính được trước khi lùi một ngày (nghĩa của `before` trong `yofina_core.dates`). None khi hạn không có `before`.
    Câu nói hạn theo mốc này ("trước {mốc}"), không nói "trước" chính hạn (đọc ra sớm thêm một ngày)."""
    if resolved is None or not resolved.before:
        return None
    return resolved.anchor_date if resolved.offset is None else resolved.date + timedelta(days=1)


def _user_goal_compact(goal: UserGoal, jar_rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Mục tiêu người dùng nói, cho model viết câu trả lời (số và ngày đúng dạng để kiểm căn cứ). `target_before_text`: mốc khi hạn là
    ngày liền trước mốc đó."""
    name = next((str(j["name"]) for j in jar_rows if j["code"] == goal.jar), goal.jar)
    out: dict[str, Any] = {"jar": name}
    if goal.target_vnd is not None:
        out["target_text"] = format_vnd(goal.target_vnd)
        out["target_short_text"] = format_vnd_short(goal.target_vnd)
    if goal.target_date is not None:
        when = date.fromisoformat(goal.target_date)
        out["target_date_text"] = f"{when.day:02d}/{when.month:02d}/{when.year}"
        out["target_day_month_text"] = f"{when.day:02d}/{when.month:02d}"
    if goal.target_before_date is not None:
        anchor = date.fromisoformat(goal.target_before_date)
        out["target_before_text"] = f"{anchor.day:02d}/{anchor.month:02d}/{anchor.year}"
    return out


def _roadmap_version_sentence(data: B.RoadmapData) -> str:
    """Câu đầu của lời kết lộ trình: bản này là gì (đề xuất, đang dùng, khác), phiên bản, số giai đoạn và số bước của khối."""
    counts = {
        "version": data.version,
        "phases": len(data.phases),
        "steps": sum(len(phase.steps) for phase in data.phases),
    }
    if data.status == "proposed":
        return notices.ROADMAP_CLOSING_PROPOSED.format(**counts)
    if data.status == "active":
        return notices.ROADMAP_CLOSING_ACTIVE.format(**counts)
    return notices.ROADMAP_CLOSING_OTHER.format(**counts)


def _roadmap_closing(
    data: B.RoadmapData, active_version: int | None, goal: Mapping[str, Any] | None
) -> str:
    """Lời kết ngắn của lượt lập lộ trình, chỉ từ dữ liệu khối vừa lưu và phiên bản đang dùng đã đọc trước khi lưu: bản này là gì,
    bản nào đang dùng, khả năng kịp mục tiêu, bước tiếp theo của người dùng."""
    parts: list[str] = [_roadmap_version_sentence(data)]
    if data.status == "proposed" and active_version is not None:
        parts.append(notices.ROADMAP_CLOSING_IN_USE.format(active=active_version))
    goal_text = None
    if goal is not None and goal.get("target_text"):
        goal_text = f"{goal['target_text']} cho hũ {goal['jar']}"
        # hạn là ngày liền trước một mốc (đặc tả có `before`): nói "trước {mốc}", không nói "trước" ngày liền trước mốc
        if when := goal.get("target_before_text") or goal.get("target_date_text"):
            goal_text += f" trước {when}"
    goal_said = data.feasibility == "infeasible" and goal_text is not None
    if goal_said:
        parts.append(notices.ROADMAP_CLOSING_GOAL_INFEASIBLE.format(goal=goal_text))
    else:
        # câu khả năng kịp chọn theo dữ kiện của bản đã lưu (mục tiêu có hạn, phải lùi hạn, chưa có hạn; V5, #39)
        parts.extend(notices.roadmap_outlook(data))
    if data.alternatives:
        parts.append(notices.ROADMAP_CLOSING_ALTERNATIVES.format(count=len(data.alternatives)))
    if goal_said:
        parts.append(notices.ROADMAP_CLOSING_GOAL_NOTE_SHORT)
    elif goal_text:
        parts.append(notices.ROADMAP_CLOSING_GOAL_NOTE.format(goal=goal_text))
    proposed_with_active = data.status == "proposed" and active_version is not None
    parts.append(
        notices.ROADMAP_CLOSING_NEXT_COMPARE if proposed_with_active else notices.ROADMAP_CLOSING_NEXT_REVIEW
    )
    return " ".join(parts)


def _match_obligation(name: str, payload: Mapping[str, Any] | None) -> Mapping[str, Any] | None:
    """Khoản nghĩa vụ ĐÃ KHAI cùng tên (so khớp không dấu); tránh tạo khoản trùng khi người dùng nói lại số tiền."""
    want = normalize(name)
    for o in ((payload or {}).get("data") or {}).get("obligations", []):
        if o.get("source") == "bnpl_auto" or o.get("status") not in (None, "active"):
            continue
        have = normalize(o["name"])
        if want and (want == have or want in have or have in want):
            return o
    return None


def _readable_amount_chip(chip: ClarifyChipIn) -> ClarifyChipIn:
    """Chip số tiền mà router để dạng số trần ("250000"): đổi nhãn và chữ gửi đi sang chữ người đọc được ("250 nghìn").

    Câu trả lời đó quay lại router như người dùng gõ; `parse_amount_vnd` đọc được cả hai dạng. Chip đã là chữ thì giữ nguyên.
    """

    def readable(text: str | None) -> str | None:
        if text is None or not text.strip().isdigit():
            return text
        amount = parse_amount_vnd(text)
        if not amount:
            return text
        short = format_vnd_short(amount)  # làm tròn một chữ số thập phân: chỉ dùng khi không đổi số tiền
        return short if parse_amount_vnd(short) == amount else format_vnd(amount)

    return ClarifyChipIn(label=readable(chip.label) or chip.label, value=readable(chip.value))


def _kind_question() -> ClarifyRequest:
    from yofina_agent.schemas import ClarifyChipIn

    c = notices.CLARIFY["obligation_kind"]
    return ClarifyRequest(
        slot="other",
        question=c["question"],
        chips=[ClarifyChipIn(label=x["label"], value=x["value"]) for x in c["chips"]],
    )


def spending_confirm_request(r: IntentResult) -> ClarifyRequest | None:
    """Câu hỏi xác nhận khi router xếp ngoài phạm vi mà vẫn trích được dấu hiệu chi tiêu (None nếu không có dấu hiệu đó).

    Dấu hiệu: số tiền, tên món hoặc loại kịch bản mua hàng. Câu ngoài phạm vi thật (cổ phiếu, vay, thời tiết...) router trả `params` rỗng
    (đo trên Nova 2 Lite 23/11), nên không vào đây. Nhãn dựng bằng mã từ tham số, không do model viết.
    """
    from yofina_agent.schemas import ClarifyChipIn

    p = r.params
    if r.intent != "out_of_scope":
        return None
    spending = p.amount_vnd is not None or (p.label or "").strip() or p.scenario_kind in (
        "one_time_purchase", "bnpl_purchase", "recurring_expense",
    )  # fmt: skip
    if not spending:
        return None
    what = " ".join(x for x in ((p.label or "").strip()[:40], format_vnd(p.amount_vnd) if p.amount_vnd else "") if x)
    question = (
        notices.CONFIRM_SPENDING_QUESTION.format(what=what) if what else notices.CONFIRM_SPENDING_QUESTION_NO_NAME
    )
    return ClarifyRequest(
        slot="other",
        question=question[:200],
        chips=[ClarifyChipIn(label=c["label"], value=c["value"]) for c in notices.CONFIRM_SPENDING_CHIPS],
    )


async def stream_turn(turn: Turn) -> AsyncIterator[BaseEvent]:
    """Chạy lượt hội thoại như một tác vụ nền và chuyển event ra ngay khi có (người gọi đã phát RUN_STARTED).

    Client ngắt kết nối (generator bị đóng) thì hủy tác vụ. Mọi đường đều kết thúc bằng `RUN_FINISHED`
    do `Turn.execute` phát; không có đường nào trả luồng rỗng.
    """
    task = asyncio.create_task(turn.execute())
    try:
        while True:
            item = await turn.queue.get()
            if item is _DONE:
                break
            yield item
    finally:
        if not task.done():
            task.cancel()
        with contextlib.suppress(asyncio.CancelledError, Exception):
            await task
