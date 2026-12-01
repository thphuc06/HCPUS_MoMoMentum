"""Dữ kiện BR-65 đi đến planner, khối Vì sao và writer xem lộ trình."""

from __future__ import annotations

import pytest
from agent_helpers import blocks_of, fixture, make_llm, route_response, run_turn, tool_response
from test_roadmap_agent import build, outline, prompt, review, scripted_tools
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


def test_vi_sao_neu_so_du_va_uu_tien_cua_nguon_da_luu_khong_goi_writer(monkeypatch):
    tools = scripted_tools(allocation=allocation())
    llm = make_llm(
        [
            route_response(intent="roadmap", roadmap_action="create"),
            tool_response(
                "draft_roadmap",
                outline(
                    from_buffer(
                        "an_uong",
                        jar_code="giai_tri",
                        amount_ref={"jar_code": "giai_tri", "field": "proposed_decrease"},
                    )
                ),
            ),
        ]
    )
    events, _, writer = run_turn("Lập lộ trình mới.", llm=llm, tools=tools, monkeypatch=monkeypatch)

    (why,) = [
        b["data"] for b in blocks_of(events) if b["type"] == "reasoning" and b["data"]["complete"]
    ]
    (step,) = why["steps"]
    assert "2.700.000 ₫" in step["seen"] and "22.000.000 ₫" in step["seen"]
    assert "Giải trí" in step["effect"] and "760.000 ₫" in step["effect"]
    assert (
        "chi không thiết yếu" in step["why"]
        and "dài hạn" in step["why"]
        and "mục tiêu" in step["why"]
    )
    assert not writer.calls and len(llm[1].calls) == 2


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
