"""Chuỗi hỏi lại nhiều lượt (#68): hỏi hũ, đổi số tiền giữ hũ, hỏi giữ hay bỏ, mỗi loại hỏi tối đa một lần trong một chuỗi.

Lịch sử AG-UI được dựng lại như frontend gửi: mỗi lượt thêm tin người dùng, rồi tin của Yofina (câu hỏi của khối `clarify`, hoặc chữ
trả lời khi đã chạy kịch bản). Router, Orchestrator và Analyst là model giả tất định, kịch bản của từng lượt khớp đúng số lần gọi model
(test kiểm kịch bản tiêu hết, không gọi thừa). Tool là `FakeTools`; `list_scenarios` đọc các `run_scenario` đã chạy trong cuộc trò chuyện.
"""

from __future__ import annotations

from typing import Any

from agent_helpers import FakeTools, blocks_of, check_agui_order, fixture, make_llm, mcp_ok, route_response, run_turn, tool_response
from test_whatif import analysis
from yofina_agent import notices
from yofina_agent.clarify import PAY_QUESTION
from yofina_agent.tools import classify_result
from test_wallet_context import _context as _wallet_context

KEEP_CHIP, DROP_CHIP = (c["value"] for c in notices.KEEP_PREVIOUS_CHIPS)
ONE_TR = {"kind": "one_time_purchase", "amount_vnd": 1_000_000, "funding_source": "jar", "jar_code": "giai_tri", "label": "đi du lịch"}
TWO_TR = {**ONE_TR, "amount_vnd": 2_000_000}
DEP = {"kind": "one_time_purchase", "amount_vnd": 300_000, "funding_source": "jar", "jar_code": "giai_tri", "label": "dép"}
DONE = "Đã tính xong khoản này."
KEEP_Q_DEP = notices.KEEP_PREVIOUS_QUESTION.format(previous="đi du lịch", jar="Giải trí", new="mua dép 300 nghìn")


def chain_analysis() -> dict[str, Any]:
    """Bản phân tích của Analyst giả cho kịch bản của chuỗi: không có số liệu (số của kịch bản do tool trả, fixture không khớp số tiền
    của chuỗi), nên lời giải thích không bị verifier trả lại và không đi qua đường suy giảm."""
    proposal = {"funding_source": "jar", "is_essential": False, "category": "spending", "risk_level": "low", "origin": "recommendation"}
    return {
        "narrative": "Mình đã tính khoản này theo hũ bạn chọn.",
        "options": [
            {"option_id": "defer", "kind": "defer", "label": "Chờ kỳ lương sau", "summary": "Chờ tới kỳ lương sau rồi mua.",
             "proposal": {"kind": "defer", **proposal}, "recommended": True},
        ],
        "follow_ups": [],
    }


class Chat:
    """Một cuộc trò chuyện: giữ lịch sử AG-UI, và tool giả (các kịch bản đã chạy)."""

    def __init__(self, monkeypatch: Any) -> None:
        self.monkeypatch = monkeypatch
        # frontend gửi danh sách hũ trong `context` (WALLET_CONTEXT): `_jar_rows` của lượt còn trống, mọi bước đọc hũ phải chịu được
        self.context = _wallet_context()
        self.messages: list[dict[str, Any]] = []
        self.ran: list[dict[str, Any]] = []  # tham số `run_scenario` của mọi lần chạy, theo thứ tự
        self.trace: list[str] = []  # mỗi lượt một dòng: tin người dùng -> câu hỏi hoặc kịch bản đã chạy
        self.last_list_calls = 0  # số lần đọc `list_scenarios` của lượt vừa chạy

    def _list(self, args: dict[str, Any]) -> Any:
        rows = []
        for args_ in reversed(self.ran):  # mới nhất trước, như `list_scenarios`
            spec = args_["scenario"]
            bundle = [*args_.get("with_scenarios", []), spec]
            rows.append({
                "scenario_id": f"00000000-0000-4000-8000-{len(rows) + 1:012d}",
                "created_at": "2026-11-21T02:00:00Z",
                "kind": spec["kind"],
                "label": " + ".join(str(b.get("label")) for b in bundle),
                "spec": spec,
                "bundle": [{"kind": b["kind"], "label": b.get("label"), "spec": b} for b in bundle],
            })
        payload = {"status": "OK", "as_of": "2026-11-21T02:00:00Z", "app_date": "2026-11-21", "data": {"scenarios": rows}}
        return classify_result("list_scenarios", mcp_ok(payload))

    def _run(self, args: dict[str, Any]) -> Any:
        self.ran.append(dict(args))
        return classify_result("run_scenario", mcp_ok(fixture("run_scenario.ok.json")))

    def say(self, text: str, router: dict[str, Any], *, plan: dict[str, Any] | None = None, analyze: bool = False) -> dict[str, Any]:
        """Một lượt. `router`: phản hồi router giả. `plan`: spec Orchestrator dựng (lượt có gọi model dựng kịch bản). `analyze`: lượt
        chạy kịch bản và có Analyst. Trả về {"clarify": câu hỏi hoặc None, "slot", "chips": [(nhãn, chữ)], "run": tham số run_scenario}."""
        self.messages.append({"id": f"u{len(self.messages) + 1}", "role": "user", "content": text})
        script = [router]
        if plan is not None:
            script.append(tool_response("plan_scenario", {"scenario": plan}))
        if analyze:
            script.append(tool_response("analyze", chain_analysis()))
        llm = make_llm(script)
        before = len(self.ran)
        tools = FakeTools({"list_scenarios": self._list, "run_scenario": self._run})
        events, _, _ = run_turn(
            None, llm=llm, monkeypatch=self.monkeypatch, tools=tools, messages=list(self.messages), context=self.context
        )
        check_agui_order(events)
        assert llm[1].script == [] and len(llm[1].calls) == len(script), f"model gọi khác kịch bản ở lượt {text!r}"
        blocks = blocks_of(events)
        clarify = next((b["data"] for b in blocks if b["type"] == "clarify"), None)
        notice = next((b["fallback_text"] for b in blocks if b["type"] == "notice"), None)
        self.last_list_calls = sum(1 for name, _ in tools.calls if name == "list_scenarios")
        answer = clarify["question"] if clarify else (notice or DONE)
        self.messages.append({"id": f"a{len(self.messages) + 1}", "role": "assistant", "content": answer})
        run = self.ran[before] if len(self.ran) > before else None
        self.trace.append(f"{text!r} -> {clarify['question'] if clarify else (notice or f'chạy {run}')}")
        return {
            "clarify": clarify["question"] if clarify else None,
            "slot": clarify["slot"] if clarify else None,
            "chips": [(c["label"], c["value"]) for c in clarify["chips"]] if clarify else [],
            "run": run,
            "notice": notice,
        }


def what_if(**fields: Any) -> dict[str, Any]:
    return route_response(intent="what_if", **fields)


def chain_du_lich_1tr_roi_2tr(chat: Chat) -> None:
    """Đến lúc đổi thành 2 triệu: hũ Giải trí đã chọn (U1–U3), khoản du lịch 2 triệu đã chạy."""
    chat.say("Tôi muốn đi du lịch tốn 1 triệu", what_if(amount_vnd=1_000_000, scenario_kind="one_time_purchase", label="đi du lịch"))
    chat.say("Giải trí", what_if(jar_text="Giải trí", funding="jar", answers_pending=True, scenario_kind="one_time_purchase"), plan=ONE_TR, analyze=True)
    chat.say(
        "Đổi ý thành 2 triệu",
        what_if(amount_vnd=2_000_000, scenario_kind="one_time_purchase", label="đi du lịch", same_item=True),
        plan=TWO_TR, analyze=True,
    )


# --- đổi số tiền sau khi đã chọn hũ ---------------------------------------------------------------
def test_doi_so_tien_sau_khi_chon_hu_giu_hu_va_chay_2_trieu(monkeypatch):
    chat = Chat(monkeypatch)
    s1 = chat.say("Tôi muốn đi du lịch tốn 1 triệu", what_if(amount_vnd=1_000_000, scenario_kind="one_time_purchase", label="đi du lịch"))
    assert s1["clarify"] == PAY_QUESTION and s1["slot"] == "jar" and s1["run"] is None, chat.trace
    s2 = chat.say("Giải trí", what_if(jar_text="Giải trí", funding="jar", answers_pending=True, scenario_kind="one_time_purchase"), plan=ONE_TR, analyze=True)
    assert s2["clarify"] is None and s2["run"]["scenario"]["amount_vnd"] == 1_000_000, chat.trace
    # U3: đổi ý thành 2 triệu (cùng khoản) -> giữ hũ Giải trí, không hỏi hũ lại, chạy 2 triệu và thay khoản 1 triệu (không gộp)
    s3 = chat.say(
        "Đổi ý thành 2 triệu",
        what_if(amount_vnd=2_000_000, scenario_kind="one_time_purchase", label="đi du lịch", same_item=True),
        plan=ONE_TR, analyze=True,  # Planner đọc lại giá cũ, số tiền sửa phải thắng.
    )
    assert s3["clarify"] is None, chat.trace
    assert s3["run"]["scenario"]["amount_vnd"] == 2_000_000 and s3["run"]["scenario"]["jar_code"] == "giai_tri", chat.trace
    assert "with_scenarios" not in s3["run"], chat.trace


def test_khoan_moi_khong_ke_thua_hu_cua_khoan_truoc(monkeypatch):
    """Khoản mới (`same_item` false hoặc null) không lấy hũ của khoản đã chạy: mã hỏi hũ như lần đầu."""
    for same in (False, None):
        chat = Chat(monkeypatch)
        chat.say("Tôi muốn đi du lịch tốn 1 triệu", what_if(amount_vnd=1_000_000, scenario_kind="one_time_purchase", label="đi du lịch"))
        chat.say("Giải trí", what_if(jar_text="Giải trí", funding="jar", answers_pending=True, scenario_kind="one_time_purchase"), plan=ONE_TR, analyze=True)
        s = chat.say("Mua dép 300 nghìn", what_if(amount_vnd=300_000, scenario_kind="one_time_purchase", label="dép", same_item=same))
        assert s["clarify"] == PAY_QUESTION and s["run"] is None, chat.trace


def test_doi_so_tien_lay_khoan_moi_nhat_bat_ke_nhan_model(monkeypatch):
    """`same_item` là khoản VỪA chạy: lấy spec chính của dòng mới nhất (tool lưu), không so nhãn model. Nhãn model khác ("xe máy") vẫn
    thay khoản đó, nhãn đã lưu ("đi du lịch") được giữ, hũ giữ nguyên."""
    chat = Chat(monkeypatch)
    chain_du_lich_1tr_roi_2tr(chat)  # U3 router đã đặt label "đi du lịch"; ở đây test riêng với nhãn khác
    s = chat.say("Đổi thành 3 triệu", what_if(amount_vnd=3_000_000, scenario_kind="one_time_purchase", label="xe máy", same_item=True), plan={**TWO_TR, "amount_vnd": 3_000_000}, analyze=True)
    assert s["clarify"] is None and s["run"]["scenario"]["amount_vnd"] == 3_000_000, chat.trace
    assert s["run"]["scenario"]["label"] == "đi du lịch" and s["run"]["scenario"]["jar_code"] == "giai_tri", chat.trace
    assert "with_scenarios" not in s["run"], chat.trace


def test_hu_moi_ro_rang_thang_hu_da_luu(monkeypatch):
    """Câu đổi số tiền có hũ mới rõ ràng: lựa chọn mới thắng, không kế thừa hũ đã lưu."""
    chat = Chat(monkeypatch)
    chain_du_lich_1tr_roi_2tr(chat)
    s = chat.say("Đổi sang 2 triệu bằng hũ Du lịch", what_if(amount_vnd=2_000_000, jar_text="Du lịch", funding="jar", same_item=True, scenario_kind="one_time_purchase"), plan={**TWO_TR, "jar_code": "du_lich"}, analyze=True)
    assert s["run"]["scenario"]["jar_code"] == "du_lich" and s["run"]["scenario"]["amount_vnd"] == 2_000_000, chat.trace


def test_doi_so_tien_khoan_tra_sau_giu_tra_sau(monkeypatch):
    """Khoản đã chạy bằng Trả sau: đổi số tiền giữ Trả sau (BnPL khác hũ), không hỏi hũ."""
    chat = Chat(monkeypatch)
    bnpl = {"kind": "bnpl_purchase", "amount_vnd": 1_200_000, "funding_source": "credit", "label": "tai nghe"}
    chat.ran.append({"scenario": bnpl, "conversation_id": "session-1"})
    s = chat.say("Đổi thành 1 triệu", what_if(amount_vnd=1_000_000, scenario_kind="bnpl_purchase", label="tai nghe", same_item=True),
                 plan={**bnpl, "amount_vnd": 1_000_000}, analyze=True)
    assert s["clarify"] is None and s["run"]["scenario"]["kind"] == "bnpl_purchase", chat.trace
    assert s["run"]["scenario"].get("funding_source") == "credit" and "jar_code" not in s["run"]["scenario"], chat.trace


def test_doi_so_tien_giu_cac_khoan_da_gop(monkeypatch):
    """Khoản vừa chạy đã gộp với khoản khác: đổi số tiền thay riêng khoản chính, khoản đã gộp giữ nguyên, không hỏi giữ/bỏ lại."""
    chat = Chat(monkeypatch)
    chat.ran.append({"scenario": DEP, "with_scenarios": [ONE_TR], "conversation_id": "session-1"})
    s = chat.say("Đổi dép thành 400 nghìn", what_if(amount_vnd=400_000, scenario_kind="one_time_purchase", label="dép", same_item=True),
                 plan={**DEP, "amount_vnd": 400_000}, analyze=True)
    assert s["clarify"] is None and s["run"]["with_scenarios"] == [ONE_TR], chat.trace
    assert s["run"]["scenario"]["amount_vnd"] == 400_000, chat.trace


def test_doi_so_tien_chi_doc_list_scenarios_mot_lan(monkeypatch):
    """Lượt đổi số tiền đọc `list_scenarios` đúng một lần (kể cả khi bước gộp cũng cần danh sách)."""
    chat = Chat(monkeypatch)
    chain_du_lich_1tr_roi_2tr(chat)
    chat.say("Đổi thành 3 triệu", what_if(amount_vnd=3_000_000, scenario_kind="one_time_purchase", label="đi du lịch", same_item=True), plan={**TWO_TR, "amount_vnd": 3_000_000}, analyze=True)
    assert chat.last_list_calls == 1, chat.last_list_calls


def test_khoan_moi_khong_doi_so_tien_van_hoi_hu_khi_thieu_hu(monkeypatch):
    """`same_item` đúng nhưng chưa có khoản nào để đổi (không có kịch bản trong cuộc trò chuyện): không đoán, hỏi hũ như khoản mới."""
    chat = Chat(monkeypatch)
    s = chat.say("Đổi thành 2 triệu", what_if(amount_vnd=2_000_000, scenario_kind="one_time_purchase", label="đi du lịch", same_item=True))
    assert s["clarify"] == PAY_QUESTION and s["run"] is None, chat.trace


def test_khoi_phuc_giu_bo_tu_lich_su_pay_keep_pay(monkeypatch):
    """Transcript kẹt (pay -> keep -> pay): lựa chọn giữ/bỏ đã trả lời phải khôi phục được khi người dùng trả lời câu hỏi hũ sau đó.
    Model giả không điền keep hay số tiền; câu trả lời "Giải trí" chạy 2 triệu giai_tri, có hoặc không gộp 1 triệu theo lựa chọn."""
    for keep in (True, False):
        chat = Chat(monkeypatch)
        chat.ran.append({"scenario": ONE_TR, "conversation_id": "session-1"})  # khoản 1 triệu đã chạy trong cuộc trò chuyện này
        chat.messages = _transcript_pay_keep_pay(keep)
        s = chat.say("Giải trí", what_if(jar_text="Giải trí", funding="jar", answers_pending=True), plan=ONE_TR, analyze=True)
        assert s["clarify"] is None and s["run"] is not None, chat.trace
        assert s["run"]["scenario"]["amount_vnd"] == 2_000_000 and s["run"]["scenario"]["jar_code"] == "giai_tri", chat.trace
        if keep:
            assert s["run"]["with_scenarios"] == [ONE_TR], chat.trace
        else:
            assert "with_scenarios" not in s["run"], chat.trace


def test_cau_tra_loi_khong_ro_khi_da_hoi_hu_thi_bao_khong_hoi_lai(monkeypatch):
    """Chốt không lặp: câu hỏi hũ đã có trong chuỗi chưa hoàn tất, người dùng trả lời không nêu hũ nào thì không phát lại câu hỏi hũ;
    mã báo lại chỗ cần chọn (thông báo, không câu hỏi, không chạy)."""
    chat = Chat(monkeypatch)
    chat.messages = [
        {"id": "h1", "role": "user", "content": "Tôi muốn đi du lịch tốn 1 triệu"},
        {"id": "h2", "role": "assistant", "content": PAY_QUESTION},  # hỏi hũ, chưa có hũ nào trong chuỗi
    ]
    s = chat.say("Không biết", what_if(answers_pending=True))
    assert s["clarify"] is None and s["run"] is None, chat.trace
    assert s["notice"] == notices.REPEATED_CLARIFY[1], chat.trace


def test_yeu_cau_moi_van_co_the_hoi_hu(monkeypatch):
    """Chốt chỉ áp trong chuỗi chưa hoàn tất: yêu cầu mới (không trả lời câu đang chờ) vẫn hỏi hũ."""
    chat = Chat(monkeypatch)
    chat.ran.append({"scenario": ONE_TR, "conversation_id": "session-1"})
    chat.messages = _transcript_pay_keep_pay(True)
    s = chat.say("Nếu mua áo 300 nghìn thì sao", what_if(amount_vnd=300_000, scenario_kind="one_time_purchase", label="áo", answers_pending=False))
    assert s["clarify"] == PAY_QUESTION, chat.trace


def _transcript_pay_keep_pay(keep: bool) -> list[dict[str, Any]]:
    """Lịch sử frontend của chuỗi: du lịch 1 triệu (đã chạy, hũ Giải trí), đổi ý thành 2 triệu hỏi hũ, hỏi giữ hay bỏ, trả lời giữ/bỏ, rồi
    câu hỏi hũ lại (kẹt ở đây trước khi sửa). Câu của Yofina là đúng chữ sản phẩm (`notices`, `clarify`)."""
    from yofina_agent.whatif import item_label

    keep_q = notices.KEEP_PREVIOUS_QUESTION.format(previous="đi du lịch", jar="Giải trí", new=item_label(TWO_TR))
    chip = KEEP_CHIP if keep else DROP_CHIP
    turns = [
        ("user", "Tôi muốn đi du lịch tốn 1tr"), ("assistant", PAY_QUESTION),
        ("user", "Giải trí"), ("assistant", DONE),
        ("user", "đổi ý thành 2 triệu"), ("assistant", PAY_QUESTION),
        ("user", "Giải trí"), ("assistant", keep_q),
        ("user", chip), ("assistant", PAY_QUESTION),
    ]
    return [{"id": f"h{i}", "role": role, "content": text} for i, (role, text) in enumerate(turns, start=1)]


# --- một chuỗi: hỏi hũ rồi hỏi giữ hay bỏ, mỗi loại một lần --------------------------------------
def test_chuoi_hoi_hu_roi_giu_thi_gop_khong_hoi_lai(monkeypatch):
    chat = Chat(monkeypatch)
    chain_du_lich_1tr_roi_2tr(chat)
    # U4: khoản mới không nêu hũ -> hỏi hũ (chuỗi của khoản dép bắt đầu)
    s4 = chat.say("Mua dép 300 nghìn", what_if(amount_vnd=300_000, scenario_kind="one_time_purchase", label="dép"))
    assert s4["clarify"] == PAY_QUESTION and s4["run"] is None, chat.trace
    # U5: chọn Giải trí -> hỏi giữ hay bỏ khoản du lịch 2 triệu (cùng hũ). Không hỏi hũ lại.
    s5 = chat.say("Giải trí", what_if(jar_text="Giải trí", funding="jar", answers_pending=True), plan=DEP)
    assert s5["clarify"] == KEEP_Q_DEP, chat.trace
    assert s5["slot"] == "other" and [v for _, v in s5["chips"]] == [KEEP_CHIP, DROP_CHIP], chat.trace
    # U6: vẫn giữ -> gộp khoản du lịch 2 triệu với dép; không hỏi hũ, không hỏi giữ hay bỏ lần nữa
    s6 = chat.say(KEEP_CHIP, what_if(keep_previous=True), plan=DEP, analyze=True)
    assert s6["clarify"] is None and s6["run"] is not None, chat.trace
    assert s6["run"]["scenario"]["label"] == "dép" and s6["run"]["with_scenarios"] == [TWO_TR], chat.trace
    assert s6["run"]["scenario"]["jar_code"] == "giai_tri", chat.trace


def test_chuoi_hoi_hu_roi_bo_thi_chi_chay_khoan_moi(monkeypatch):
    chat = Chat(monkeypatch)
    chain_du_lich_1tr_roi_2tr(chat)
    chat.say("Mua dép 300 nghìn", what_if(amount_vnd=300_000, scenario_kind="one_time_purchase", label="dép"))
    chat.say("Giải trí", what_if(jar_text="Giải trí", funding="jar", answers_pending=True), plan=DEP)
    s6 = chat.say(DROP_CHIP, what_if(keep_previous=False), plan=DEP, analyze=True)
    assert s6["clarify"] is None and s6["run"] is not None, chat.trace
    assert "with_scenarios" not in s6["run"] and s6["run"]["scenario"]["amount_vnd"] == 300_000, chat.trace
    assert s6["run"]["scenario"]["jar_code"] == "giai_tri", chat.trace


def test_chan_lap_sau_khi_da_tra_loi_giu_hay_bo(monkeypatch):
    """Sau khi trả lời giữ/bỏ, một câu sau trong cùng chuỗi không hỏi giữ/bỏ lại và không hỏi hũ lại."""
    chat = Chat(monkeypatch)
    chain_du_lich_1tr_roi_2tr(chat)
    chat.say("Mua dép 300 nghìn", what_if(amount_vnd=300_000, scenario_kind="one_time_purchase", label="dép"))
    chat.say("Giải trí", what_if(jar_text="Giải trí", funding="jar", answers_pending=True), plan=DEP)
    chat.say(KEEP_CHIP, what_if(keep_previous=True), plan=DEP, analyze=True)
    # câu tiếp theo về cùng khoản dép: mã không đưa lại câu hỏi giữ/bỏ, cũng không hỏi hũ (khoản dép đã có hũ)
    s7 = chat.say("Đổi ý thành 400 nghìn",what_if(amount_vnd=400_000, scenario_kind="one_time_purchase", label="dép", same_item=True), plan={**DEP, "amount_vnd": 400_000}, analyze=True)
    assert s7["clarify"] is None and s7["run"] is not None, chat.trace
    assert s7["run"]["scenario"]["jar_code"] == "giai_tri" and s7["run"]["scenario"]["amount_vnd"] == 400_000, chat.trace
    # khoản dép cũ (300k) được thay bằng 400k; khoản du lịch đã giữ ở U6 vẫn gộp, không hỏi giữ hay bỏ lại
    assert s7["run"]["with_scenarios"] == [TWO_TR], chat.trace


# --- bộ chấm ca golden đổi số tiền (`evals/run.py`, `run_terms`) -------------------------------------
def _evals():
    import importlib.util
    from pathlib import Path

    root = Path(__file__).resolve().parents[3]
    spec = importlib.util.spec_from_file_location("evals_run_chain", root / "evals" / "run.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


def _run_terms():
    return _evals().run_terms


def test_bo_cham_run_terms_doc_lan_chay_cuoi_cua_hu_va_so_tien():
    import json

    run_terms = _run_terms()

    def call(spec: dict[str, Any]) -> dict[str, Any]:
        return {"name": "run_scenario", "args": json.dumps({"scenario": spec}), "result": "{}"}  # khóa `scenario` như whatif.build_plan

    run = {"tools": [call({"jar_code": "giai_tri", "amount_vnd": 1_000_000}), call({"jar_code": "giai_tri", "amount_vnd": 2_000_000})]}
    assert run_terms(run, {"expect_jar_code": "giai_tri", "expect_amount_vnd": 2_000_000})["ok"]
    bad = run_terms(run, {"expect_amount_vnd": 1_000_000})  # lần chạy CUỐI là 2 triệu, không phải 1 triệu
    assert not bad["ok"] and bad["fails"] == ["amount_vnd:2000000!=1000000"]
    assert run_terms(run, {"expect_jar_code": "du_lich"})["fails"] == ["jar_code:giai_tri!=du_lich"]
    assert not run_terms({"tools": []}, {"expect_jar_code": "giai_tri"})["ok"]  # không có lần chạy thì trượt
    assert run_terms({"tools": [{"name": "run_scenario", "args": "{}"}]}, {"expect_jar_code": "giai_tri"})["fails"] == ["khong_co_tham_so_scenario"]
    assert run_terms({"tools": [], "error": "boom"}, {"expect_jar_code": "giai_tri"})["fails"] == ["run_error"]


# --- runner golden: ca nhiều lượt cùng một session id (stub invoke, ca lấy từ phase3.jsonl) ---------------------
def _sse(*events: dict[str, Any]) -> list[str]:
    import json as _json

    return [f"data: {_json.dumps(e, ensure_ascii=False)}" for e in events]


def _clarify_stream(question: str) -> list[str]:
    return _sse({"type": "ACTIVITY_SNAPSHOT", "content": {"type": "clarify", "data": {"slot": "jar", "question": question, "chips": []}}},
                {"type": "RUN_FINISHED"})


def _scenario_stream(args: dict[str, Any], text: str) -> list[str]:
    import json as _json

    return _sse(
        {"type": "TOOL_CALL_START", "toolCallId": "t1", "toolCallName": "forecast___run_scenario"},
        {"type": "TOOL_CALL_ARGS", "toolCallId": "t1", "delta": _json.dumps(args)},
        {"type": "TOOL_CALL_RESULT", "toolCallId": "t1", "content": "{}"},
        {"type": "TEXT_MESSAGE_CONTENT", "delta": text},
        {"type": "RUN_FINISHED"},
    )


def _golden_case(case_id: str) -> dict[str, Any]:
    from pathlib import Path

    path = Path(__file__).resolve().parents[3] / "evals" / "golden" / "phase3.jsonl"
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip() and f'"id": "{case_id}"' in line:
            import json as _json

            return _json.loads(line)
    raise AssertionError(f"không có ca {case_id}")


def _stub_invoke(scenario_for: dict[str, dict[str, Any]], calls: list[tuple[str, Any, str]]):
    """invoke giả theo câu của người dùng. Ghi (câu, lịch sử, sid). Câu về hũ -> khối clarify; câu có kịch bản -> run_scenario."""

    def invoke(question: str, history: Any, sid: str) -> list[str]:
        calls.append((question, history, sid))
        if question not in scenario_for:
            return _clarify_stream("Bạn định trả khoản này bằng hũ nào, hay bằng Trả sau (mô phỏng)?")
        return _scenario_stream({"scenario": scenario_for[question]}, "Đã tính xong.")

    return invoke


def test_runner_golden_ba_luot_mot_session_va_cham_dung_scenario():
    evals = _evals()
    case = _golden_case("multiturn-amount-change-keeps-jar")
    assert [t["question"] for t in case["same_session_turns"]] == ["Tôi muốn đi du lịch tốn 1 triệu", "Giải trí"]
    calls: list[tuple[str, Any, str]] = []
    stub = _stub_invoke(
        {
            "Giải trí": {"kind": "one_time_purchase", "amount_vnd": 1_000_000, "jar_code": "giai_tri", "label": "đi du lịch"},
            "Đổi ý thành 2 triệu": {"kind": "one_time_purchase", "amount_vnd": 2_000_000, "jar_code": "giai_tri", "label": "đi du lịch"},
        },
        calls,
    )
    run = evals.execute_case(case, invoke_fn=stub, api=None, pace=lambda: None)
    # ba lần gọi, một session id; lượt 2 và 3 nhận lịch sử thật của lượt trước (câu hỏi của khối clarify ở lượt 1)
    assert len(calls) == 3 and len({sid for _, _, sid in calls}) == 1, calls
    assert calls[1][1][-1]["content"] == "Bạn định trả khoản này bằng hũ nào, hay bằng Trả sau (mô phỏng)?"
    assert len(calls[2][1]) == 4 and calls[2][0] == "Đổi ý thành 2 triệu"
    turns = run["session_turns"]
    assert turns[0]["clarify_slot"] == "jar" and turns[1]["run_scenario"]["amount_vnd"] == 1_000_000
    assert evals.session_turns_score(turns)["ok"], turns
    assert evals.run_terms(run, case)["ok"] and run["tools"][0]["name"] == "run_scenario"  # lượt chính: 2 triệu giai_tri


def test_golden_tu_choi_gop_lai_khoan_da_thay():
    import json

    evals = _evals()
    case = _golden_case("multiturn-amount-change-keeps-jar")
    run = {"tools": [{"name": "run_scenario", "args": json.dumps({"scenario": TWO_TR, "with_scenarios": [ONE_TR]})}]}
    assert not evals.run_terms(run, case)["ok"]


def test_golden_khong_dat_khi_thieu_bang_chung_luot_truoc():
    evals = _evals()
    case = _golden_case("multiturn-amount-change-keeps-jar")
    run = {"tools": [], "blocks": [], "text": "", "finished": None, "error": None}
    assert not evals.score(run, case, "golden")["session_turns"]["ok"]


def test_runner_golden_hu_sai_hoac_thieu_scenario_bi_trươt():
    evals = _evals()
    case = _golden_case("multiturn-amount-change-keeps-jar")
    calls: list[tuple[str, Any, str]] = []
    wrong = _stub_invoke(
        {
            "Giải trí": {"kind": "one_time_purchase", "amount_vnd": 1_000_000, "jar_code": "giai_tri", "label": "đi du lịch"},
            "Đổi ý thành 2 triệu": {"kind": "one_time_purchase", "amount_vnd": 2_000_000, "jar_code": "du_lich", "label": "đi du lịch"},
        },
        calls,
    )
    run = evals.execute_case(case, invoke_fn=wrong, api=None, pace=lambda: None)
    assert not evals.run_terms(run, case)["ok"] and "jar_code:du_lich!=giai_tri" in evals.run_terms(run, case)["fails"]
    # lượt 2 không chạy kịch bản: lỗi ở lượt cùng phiên phải làm ca trượt, không bị coi là đạt
    missing = _stub_invoke({"Đổi ý thành 2 triệu": {"kind": "one_time_purchase", "amount_vnd": 2_000_000, "jar_code": "giai_tri"}}, [])
    run2 = evals.execute_case(case, invoke_fn=missing, api=None, pace=lambda: None)
    assert not evals.session_turns_score(run2["session_turns"])["ok"]  # lượt 2 không có run_scenario: trượt

    def boom(question: str, history: Any, sid: str) -> list[str]:
        if question == "Giải trí":
            raise RuntimeError("mất kết nối")
        return _scenario_stream({"scenario": {"amount_vnd": 2_000_000, "jar_code": "giai_tri"}}, "")

    run3 = evals.execute_case(case, invoke_fn=boom, api=None, pace=lambda: None)
    assert "lượt 2: lỗi" in evals.session_turns_score(run3["session_turns"])["fails"]
