"""BR-65 trên đường lập và lưu lộ trình; chỉ model và Gateway ở ranh giới test."""

from __future__ import annotations

import pytest
from agent_helpers import agent_settings, fixture, mcp_ok
from test_roadmap_agent import (
    args_for,
    build,
    later_phase,
    obligations_result,
    outline,
    prompt,
    review,
    scripted_tools,
)
from test_roadmap_spend_spike import from_buffer
from yofina_agent.tools import classify_result


def allocation(target_vnd=22_000_000):
    result = fixture("optimize_allocation.ok.json")
    if target_vnd is not None:
        result["data"]["buffer_target_vnd"] = target_vnd
    return result


def saved_move(tools):
    (draft,) = args_for(tools, "save_roadmap")
    (move,) = [s for p in draft["phases"] for s in p["steps"] if s["kind"] == "set_aside"]
    return move


def test_dem_chua_dat_dich_va_co_nguon_khac_thi_sua_buoc():
    # Số tiền 600.000 ₫ đã resolve của bước, hũ Giải trí khả dụng 760.000 ₫.
    tools = scripted_tools(allocation=allocation())
    proposed = from_buffer("an_uong")
    revised = from_buffer(
        "an_uong",
        jar_code="giai_tri",
        amount_ref={"jar_code": "giai_tri", "field": "proposed_decrease"},
    )
    result, client, _ = build(tools, outline(proposed), outline(revised))

    assert result.outcome.ok
    (feedback,) = prompt(client, 1)["feedback"]
    assert (
        feedback["rule_id"] == "buffer_before_goal" and feedback["step_id"] == proposed["step_id"]
    )
    assert "BR-65" in feedback["message"] and "Giải trí" in feedback["message"]
    assert "760.000 ₫" in feedback["message"]
    move = saved_move(tools)
    assert (move["jar_code"], move["to_jar_code"], move["amount_vnd"]) == (
        "giai_tri",
        "an_uong",
        600_000,
    )


def balances_result(*, travel=1_800_000, extras=(), explicit_buffer=False):
    payload = fixture("get_jar_balances.ok.json")
    for jar in payload["data"]["jars"]:
        if jar["code"] == "du_lich":
            jar["balance_vnd"] = travel
        if jar["code"] == "du_phong" and explicit_buffer:
            jar.update(kind="saving", purpose="buffer")
    payload["data"]["jars"].extend(extras)
    return lambda _args: classify_result("get_jar_balances", mcp_ok(payload))


def saving(code, name, purpose, balance):
    return {
        "code": code,
        "name": name,
        "kind": "saving",
        "purpose": purpose,
        "balance_vnd": balance,
        "split_percent": 0,
        "color_key": "blue",
        "icon_key": "shield",
    }


def plan_with_savings(*extras):
    result = allocation()
    base = result["data"]["lines"][-2]
    result["data"]["lines"].extend(
        {
            **base,
            "jar": {k: jar[k] for k in ("code", "name", "color_key", "icon_key", "purpose")},
            "is_essential": False,
            "floor_vnd": 0,
            "current_monthly_vnd": 0,
            "proposed_monthly_vnd": 0,
            "split_percent_current": 0,
            "split_percent_proposed": 0,
        }
        for jar in extras
    )
    return result


def test_dem_chua_dat_dich_khong_co_mot_nguon_du_tien_thi_cho_qua():
    # Giải trí có 760.000 ₫ nhưng dành 375.000 ₫ trả tiền điện. Du lịch có 300.000 ₫.
    # Cộng hai hũ thì đủ, từng hũ không đủ cho khoản chuyển 600.000 ₫.
    tools = scripted_tools(
        allocation=allocation(),
        get_jar_balances=balances_result(travel=300_000),
        get_obligations=obligations_result(**{"Tiền điện": "giai_tri"}),
    )
    result, _, scope = build(tools, outline(from_buffer("an_uong")))

    assert result.outcome.ok and scope.calls == 1
    assert saved_move(tools)["jar_code"] == "du_phong"


def test_dem_dat_dich_thi_cho_qua():
    tools = scripted_tools(
        allocation=allocation(2_700_000),
        get_jar_balances=balances_result(explicit_buffer=True),
    )
    result, _, scope = build(tools, outline(from_buffer("an_uong")))

    assert result.outcome.ok and scope.calls == 1
    assert saved_move(tools)["jar_code"] == "du_phong"


def test_dich_br64_la_cua_hu_dem_dau_tien():
    second = saving("quy_gap", "Quỹ gấp", "buffer", 1_300_000)
    tools = scripted_tools(
        allocation=allocation(4_000_000),
        get_jar_balances=balances_result(extras=(second,), explicit_buffer=True),
    )
    result, client, _ = build(tools, outline(from_buffer("an_uong")), outline(review()))

    assert result.outcome.ok
    (feedback,) = prompt(client, 1)["feedback"]
    assert feedback["rule_id"] == "buffer_before_goal"
    assert "2.700.000 ₫ / 4.000.000 ₫" in feedback["message"]
    assert "Quỹ gấp" not in feedback["message"]


def test_nguoi_dung_noi_ro_lay_du_phong_sang_hu_thiet_yeu_thi_cho_qua():
    draft = outline(from_buffer("an_uong"))
    draft["buffer_to_jars"] = ["an_uong"]
    tools = scripted_tools(allocation=allocation())
    result, _, scope = build(
        tools, draft, user_request="Chuyển từ hũ Dự phòng sang Ăn uống giúp mình."
    )

    assert result.outcome.ok and scope.calls == 1
    assert saved_move(tools)["jar_code"] == "du_phong"


def test_hu_nhan_khong_thiet_yeu_van_dung_br42():
    tools = scripted_tools(allocation=allocation())
    result, client, _ = build(tools, outline(from_buffer()), outline(review()))

    assert result.outcome.ok
    (feedback,) = prompt(client, 1)["feedback"]
    assert feedback["rule_id"] == "emergency_not_for_discretionary"


@pytest.mark.parametrize("is_null", [False, True], ids=["thiếu trường", "đích null"])
def test_forecast_cu_hoac_khong_co_dich_thi_giu_hanh_vi_cu(is_null):
    optimized = allocation(None)
    if is_null:
        optimized["data"]["buffer_target_vnd"] = None
    tools = scripted_tools(allocation=optimized)
    result, _, scope = build(tools, outline(from_buffer("an_uong")))

    assert result.outcome.ok and scope.calls == 1
    assert saved_move(tools)["jar_code"] == "du_phong"


def test_hu_nguoi_dung_dan_giu_khong_tinh_la_nguon_thay_the():
    draft = outline(from_buffer("an_uong"))
    draft["protect_jars"] = ["giai_tri"]
    tools = scripted_tools(
        allocation=allocation(), get_jar_balances=balances_result(travel=300_000)
    )
    result, _, scope = build(tools, draft, user_request="Giữ nguyên hũ Giải trí.")

    assert result.outcome.ok and scope.calls == 1
    assert saved_move(tools)["jar_code"] == "du_phong"


def test_vong_sua_chi_neu_nguon_du_tien_theo_thu_tu_uu_tien():
    long_term = saving("dai_han", "Quỹ dài hạn", "long_term", 810_000)
    sinking = saving("quy_don", "Quỹ dồn", "sinking", 990_000)
    tools = scripted_tools(
        allocation=plan_with_savings(long_term, sinking),
        get_jar_balances=balances_result(extras=(long_term, sinking)),
        get_obligations=obligations_result(**{"Tiền điện": "giai_tri"}),
    )
    result, client, _ = build(tools, outline(from_buffer("an_uong")), outline(review()))

    assert result.outcome.ok
    (feedback,) = prompt(client, 1)["feedback"]
    message = feedback["message"]
    assert "Giải trí" not in message and "Quỹ dồn" not in message
    assert message.index("Quỹ dài hạn (tích lũy dài hạn, 810.000 ₫)") < message.index(
        "Du lịch (mục tiêu, 1.800.000 ₫)"
    )


def test_buoc_hang_thang_khong_so_voi_nguon_thay_the_lam_ngay():
    tools = scripted_tools(allocation=allocation(), checks=("ok", "ok"))
    move = from_buffer(
        "nghia_vu",
        kind="pay_obligation",
        amount_ref={"jar_code": "nghia_vu", "field": "proposed_increase"},
    )
    result, _, scope = build(tools, later_phase(move))

    assert result.outcome.ok and scope.calls == 1
    (draft,) = args_for(tools, "save_roadmap")
    assert draft["phases"][1]["steps"][0]["jar_code"] == "du_phong"


def test_br65_duoc_sua_khi_da_du_khuon_va_con_ngan_sach():
    settings = agent_settings(roadmap_accept_min_phases=1, roadmap_accept_min_steps=1)
    kept = review()
    tools = scripted_tools(allocation=allocation())
    result, client, _ = build(
        tools,
        outline(from_buffer("an_uong"), kept),
        outline(kept),
        settings=settings,
    )

    assert result.outcome.ok
    assert prompt(client, 1)["feedback"][0]["rule_id"] == "buffer_before_goal"


def test_khi_het_ngan_sach_buoc_hop_le_van_duoc_luu():
    settings = agent_settings(max_model_calls_per_turn=1)
    kept = review()
    tools = scripted_tools(allocation=allocation())
    result, _, scope = build(tools, outline(from_buffer("an_uong"), kept), settings=settings)

    assert result.outcome.ok and scope.calls == 1
    (draft,) = args_for(tools, "save_roadmap")
    assert [s["step_id"] for p in draft["phases"] for s in p["steps"]] == [kept["step_id"]]
