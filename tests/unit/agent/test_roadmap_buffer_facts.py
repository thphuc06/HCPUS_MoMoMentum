"""Dữ kiện BR-65 đi đến planner, khối Vì sao và writer xem lộ trình."""

from __future__ import annotations

import pytest
from agent_helpers import blocks_of, fixture, make_llm, route_response, run_turn, tool_response
from test_roadmap_agent import args_for, build, outline, prompt, review, scripted_tools
from test_roadmap_buffer_priority import allocation
from test_roadmap_spend_spike import from_buffer


def test_planner_thay_so_du_dich_phan_thieu_va_nguon_kha_dung():
    result, client, _ = build(scripted_tools(allocation=allocation()), outline(review()))

    assert result.outcome.ok
    sent = prompt(client)
    facts = sent["context"]["buffer_priority"]
    assert (facts["balance_vnd"], facts["target_vnd"], facts["shortfall_vnd"]) == (
        2_700_000,
        22_000_000,
        19_300_000,
    )
    assert [(row["role"], row["available_vnd"]) for row in facts["sources"]] == [
        ("non_essential_spending", 760_000),
        ("goal", 1_800_000),
    ]
    assert "19.300.000 ₫" in sent["reason_numbers"]


def _move_from_giai_tri():
    return from_buffer(
        "an_uong",
        jar_code="giai_tri",
        amount_ref={"jar_code": "giai_tri", "field": "proposed_decrease"},
    )


def _buffer_reason():
    """Một bước lập luận model trích luật giữ quỹ đệm, không có số (khỏi phụ thuộc bảng số của ngữ cảnh)."""
    return {
        "seen": "Quỹ đệm còn dưới đích nên chưa nên rút.",
        "why": "Đệm mỏng thì một khoản bất ngờ cũng làm bạn phải vay.",
        "effect": "Bù Ăn uống từ hũ Giải trí, giữ nguyên quỹ đệm.",
        "basis": ["rule:buffer_before_goal"],
    }


def test_lap_luan_chi_la_chu_cua_planner_khong_chen_buoc_do_ma_dung(monkeypatch):
    """C1 (#66): model không trả lập luận thì không có khối lập luận nào, kể cả khi bước lấy từ nguồn thay cho quỹ đệm; câu về
    thứ tự nguồn không được mã dựng rồi đặt vào khối "Mình đã cân nhắc"."""
    tools = scripted_tools(allocation=allocation())
    llm = make_llm(
        [
            route_response(intent="roadmap", roadmap_action="create"),
            tool_response("draft_roadmap", outline(_move_from_giai_tri())),
        ]
    )
    events, _, writer = run_turn("Lập lộ trình mới.", llm=llm, tools=tools, monkeypatch=monkeypatch)

    assert any(b["type"] == "roadmap" for b in blocks_of(events))
    assert not [b for b in blocks_of(events) if b["type"] == "reasoning"]
    (saved,) = args_for(tools, "save_roadmap")
    assert "reasoning" not in saved
    assert not writer.calls and len(llm[1].calls) == 2


def test_planner_trich_luat_giu_quy_dem_khi_dem_duoi_dich_va_lap_luan_luu_kem_ban_nhap(monkeypatch):
    """Quỹ đệm dưới đích: luật `buffer_before_goal` (mã đã chạy cho từng bước) có trong danh mục căn cứ của model, nhãn do mã ghi.
    Lập luận đã kiểm được gửi kèm bản nháp cho save_roadmap, đúng bằng khối phát trong chat."""
    draft = outline(_move_from_giai_tri())
    draft["reasoning"] = [_buffer_reason()]
    draft["conclusion"] = {
        "text": "Bắt đầu từ bước bù Ăn uống.",
        "step_id": "lay_du_phong",
        "personal": [],
    }
    tools = scripted_tools(allocation=allocation())
    llm = make_llm(
        [
            route_response(intent="roadmap", roadmap_action="create"),
            tool_response("draft_roadmap", draft),
        ]
    )
    events, _, _ = run_turn("Lập lộ trình mới.", llm=llm, tools=tools, monkeypatch=monkeypatch)

    catalog = {row["ma"]: row["ten"] for row in prompt(llm[1], 1)["can_cu"]}
    assert catalog["rule:buffer_before_goal"] == "Giữ quỹ đệm trước mục tiêu"
    (why,) = [
        b["data"] for b in blocks_of(events) if b["type"] == "reasoning" and b["data"]["complete"]
    ]
    (step,) = why["steps"]
    assert step["seen"] == _buffer_reason()["seen"]
    assert step["basis"] == [
        {"kind": "rule", "ref": "buffer_before_goal", "label": "Giữ quỹ đệm trước mục tiêu"}
    ]
    assert why["conclusion"]["step_id"] == "lay_du_phong"
    (saved,) = args_for(tools, "save_roadmap")
    assert saved["reasoning"] == why


def test_khong_trich_duoc_luat_giu_quy_dem_khi_dem_da_du(monkeypatch):
    """Không có đích quỹ đệm (bộ tối ưu không trả) thì mã không xét luật đó: không có trong danh mục, bước chỉ dựa vào nó bị bỏ."""
    draft = outline(review())
    draft["reasoning"] = [_buffer_reason()]
    tools = scripted_tools(allocation=allocation(target_vnd=None))
    llm = make_llm(
        [
            route_response(intent="roadmap", roadmap_action="create"),
            tool_response("draft_roadmap", draft),
        ]
    )
    events, _, _ = run_turn("Lập lộ trình mới.", llm=llm, tools=tools, monkeypatch=monkeypatch)

    assert "rule:buffer_before_goal" not in {row["ma"] for row in prompt(llm[1], 1)["can_cu"]}
    assert not [b for b in blocks_of(events) if b["type"] == "reasoning"]
    assert "reasoning" not in args_for(tools, "save_roadmap")[0]


def test_xem_lo_trinh_writer_nhan_ly_do_chuyen_tien_trong_ban_da_luu(monkeypatch):
    payload = fixture("get_roadmap.ok.json")
    expected = next(
        s for p in payload["data"]["phases"] for s in p["steps"] if s.get("to_jar_code")
    )
    tools = scripted_tools(latest=(payload,))
    llm = make_llm([route_response(intent="roadmap", roadmap_action="view")])
    _, _, writer = run_turn(
        "Vì sao lộ trình dùng nguồn này?", llm=llm, tools=tools, monkeypatch=monkeypatch
    )

    (call,) = writer.calls
    assert call["task"] == "roadmap"
    facts = next(
        row for row in call["compact"]["funding_transfers"] if row["title"] == expected["title"]
    )
    assert facts["reason"] == expected["reason"]
    assert (facts["from_jar_code"], facts["to_jar_code"]) == (
        expected["jar_code"],
        expected["to_jar_code"],
    )


@pytest.mark.parametrize("concurrent", [True, False], ids=["lượt khác lưu trước", "lượt này lưu"])
def test_ly_do_planner_chi_gan_vao_ban_luot_nay_luu(monkeypatch, concurrent):
    draft = outline(review())
    funding_reason = {
        "seen": "Quỹ đệm mới có 2.700.000 ₫.",
        "why": "Quỹ đệm dưới đích.",
        "effect": "Giữ đệm trước mục tiêu.",
        "basis": ["tool:optimize_allocation"],
    }
    draft["reasoning"] = [funding_reason]
    tools = scripted_tools(
        allocation=allocation(),
        latest=("error_not_found", fixture("save_roadmap.ok.json")),
        saves=("error_version_conflict" if concurrent else "ok",),
    )
    llm = make_llm(
        [
            route_response(intent="roadmap", roadmap_action="create"),
            tool_response("draft_roadmap", draft),
        ]
    )
    events, _, _ = run_turn("Lập lộ trình mới.", llm=llm, tools=tools, monkeypatch=monkeypatch)

    assert any(b["type"] == "roadmap" for b in blocks_of(events))
    complete = [
        b["data"] for b in blocks_of(events) if b["type"] == "reasoning" and b["data"]["complete"]
    ]
    if concurrent:
        assert not complete
    else:
        (why,) = complete
        assert funding_reason["seen"] in [step["seen"] for step in why["steps"]]
