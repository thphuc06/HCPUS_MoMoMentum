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

KEEP_CHIP, DROP_CHIP = (c["value"] for c in notices.KEEP_PREVIOUS_CHIPS)
ONE_TR = {"kind": "one_time_purchase", "amount_vnd": 1_000_000, "funding_source": "jar", "jar_code": "giai_tri", "label": "đi du lịch"}
TWO_TR = {**ONE_TR, "amount_vnd": 2_000_000}
DEP = {"kind": "one_time_purchase", "amount_vnd": 300_000, "funding_source": "jar", "jar_code": "giai_tri", "label": "dép"}
DONE = "Đã tính xong khoản này."
KEEP_Q_DEP = notices.KEEP_PREVIOUS_QUESTION.format(previous="đi du lịch", jar="Giải trí", new="mua dép 300 nghìn")


class Chat:
    """Một cuộc trò chuyện: giữ lịch sử AG-UI, và tool giả (các kịch bản đã chạy)."""

    def __init__(self, monkeypatch: Any) -> None:
        self.monkeypatch = monkeypatch
        self.messages: list[dict[str, Any]] = []
        self.ran: list[dict[str, Any]] = []  # tham số `run_scenario` của mọi lần chạy, theo thứ tự
        self.trace: list[str] = []  # mỗi lượt một dòng: tin người dùng -> câu hỏi hoặc kịch bản đã chạy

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
            script.append(tool_response("analyze", analysis()))
        llm = make_llm(script)
        before = len(self.ran)
        tools = FakeTools({"list_scenarios": self._list, "run_scenario": self._run})
        events, _, _ = run_turn(None, llm=llm, monkeypatch=self.monkeypatch, tools=tools, messages=list(self.messages))
        check_agui_order(events)
        assert llm[1].script == [], f"model gọi khác kịch bản ở lượt {text!r}"
        blocks = blocks_of(events)
        clarify = next((b["data"] for b in blocks if b["type"] == "clarify"), None)
        self.messages.append({
            "id": f"a{len(self.messages) + 1}", "role": "assistant", "content": clarify["question"] if clarify else DONE,
        })
        run = self.ran[before] if len(self.ran) > before else None
        self.trace.append(f"{text!r} -> {clarify['question'] if clarify else f'chạy {run}'}")
        return {
            "clarify": clarify["question"] if clarify else None,
            "slot": clarify["slot"] if clarify else None,
            "chips": [(c["label"], c["value"]) for c in clarify["chips"]] if clarify else [],
            "run": run,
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
        plan=TWO_TR, analyze=True,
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


def test_doi_so_tien_nhung_khac_mon_thi_khong_thay_khoan_cu(monkeypatch):
    """Cờ `same_item` đúng nhưng nhãn không khớp khoản đã chạy: không tìm được hũ để kế thừa nên hỏi hũ, không đoán."""
    chat = Chat(monkeypatch)
    chat.say("Tôi muốn đi du lịch tốn 1 triệu", what_if(amount_vnd=1_000_000, scenario_kind="one_time_purchase", label="đi du lịch"))
    chat.say("Giải trí", what_if(jar_text="Giải trí", funding="jar", answers_pending=True, scenario_kind="one_time_purchase"), plan=ONE_TR, analyze=True)
    s = chat.say("Đổi thành 2 triệu", what_if(amount_vnd=2_000_000, scenario_kind="one_time_purchase", label="xe máy", same_item=True))
    assert s["clarify"] == PAY_QUESTION and s["run"] is None, chat.trace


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
def _run_terms():
    import importlib.util
    from pathlib import Path

    root = Path(__file__).resolve().parents[3]
    spec = importlib.util.spec_from_file_location("evals_run_chain", root / "evals" / "run.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module.run_terms


def test_bo_cham_run_terms_doc_lan_chay_cuoi_cua_hu_va_so_tien():
    import json

    run_terms = _run_terms()

    def call(spec: dict[str, Any]) -> dict[str, Any]:
        return {"name": "run_scenario", "args": json.dumps({"spec": spec}), "result": "{}"}

    run = {"tools": [call({"jar_code": "giai_tri", "amount_vnd": 1_000_000}), call({"jar_code": "giai_tri", "amount_vnd": 2_000_000})]}
    assert run_terms(run, {"expect_jar_code": "giai_tri", "expect_amount_vnd": 2_000_000})["ok"]
    bad = run_terms(run, {"expect_amount_vnd": 1_000_000})  # lần chạy CUỐI là 2 triệu, không phải 1 triệu
    assert not bad["ok"] and bad["fails"] == ["amount_vnd:2000000!=1000000"]
    assert run_terms(run, {"expect_jar_code": "du_lich"})["fails"] == ["jar_code:giai_tri!=du_lich"]
    assert not run_terms({"tools": []}, {"expect_jar_code": "giai_tri"})["ok"]  # không có lần chạy thì trượt
