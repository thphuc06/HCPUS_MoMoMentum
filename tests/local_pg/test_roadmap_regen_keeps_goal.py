"""Video cảnh 5 → 6 đầu cuối (01/12): Minh nói "để dành 5 triệu trước Tết", lượt chat lập lộ trình với mục tiêu đó (`UserGoal`, không lưu
vào hũ), Minh bấm "Dùng bản mới"; rồi nạp sao kê hai tuần, PELT xác nhận đổi hành vi Ăn uống và Lambda sinh lại lộ trình (`RoadmapRunner`
thật, Roadmap agent thật, hai Lambda tool thật, LP thật trên PostgreSQL cục bộ; model planner giả tất định của test cảnh 4).

Khẳng định: bản sinh lại GIỮ mục tiêu người dùng đã chấp nhận (hũ Du lịch 5.000.000 ₫, hạn trước Tết) thay vì quay về mục tiêu khai ở hũ
(6.000.000 ₫, 01/04/2027 của persona). Trước bản sửa `_adopted_goal_entries`, bộ tối ưu của job sinh lại không nhận `goals` nên bản 4 bỏ
mọi bước của mục tiêu Tết (thấy trên app 01/12, Runtime v41). Mục tiêu vẫn không được ghi vào hũ.

Chạy riêng như test cảnh 4 (cùng bộ `--with`):

    uv run --python 3.12 --no-project --with pgserver --with "psycopg[binary]" --with pydantic --with pytest --with jsonschema \
        --with pyyaml --with referencing --with numpy --with boto3 --with scipy --with ruptures \
        pytest tests/local_pg/test_roadmap_regen_keeps_goal.py -p no:cacheprovider -s
"""

from __future__ import annotations

import asyncio
import json

from conftest import ANCHOR
from ledger_fakes import http_event
from pipeline_helpers import make_settings
from test_change_flow import FakeEvents, upload_scene4
from test_roadmap_regen_scene4 import (
    FORECAST,
    LEDGER,
    LocalAllocation,
    LocalLambda,
    Planner,
    _llm,
    _tool,
)
from yofina_agent.roadmap_agent import UserGoal, build_roadmap
from yofina_agent.settings import AgentSettings
from yofina_roadmap.events import parse_event
from yofina_roadmap.repo import RoadmapRepo
from yofina_roadmap.runner import RoadmapRunner
from yofina_roadmap.settings import STAGES, RoadmapSettings
from yofina_roadmap.tool_caller import LambdaTools

from yofina_core.llm import TurnScope
from yofina_forecast import change
from yofina_forecast.events import ForecastEventPublisher
from yofina_forecast.repo import ForecastRepo
from yofina_forecast.runner import Pipeline
from yofina_ledger.rest_api import handle_http

USER = "sub-canh56-muc-tieu"


def test_sinh_lai_sau_sao_ke_giu_muc_tieu_tet_da_dung(env):
    pipeline = Pipeline(ForecastRepo(env.db), make_settings(n_paths_full=600, n_paths_fast=400), None, clock=env.clock)
    r = handle_http(http_event("POST", "/demo/reset", sub=USER, groups="persona-minh"), env.svc)
    assert r["statusCode"] == 200, r
    assert pipeline.run_user(USER, trigger="reset").status == "ok"
    jars = {j["code"]: j for j in _tool(env, "ledger___get_jar_balances", user=USER)["data"]["jars"]}
    # hũ mục tiêu của persona (bộ hũ mặc định 0057: `purpose` goal, 6.000.000 ₫ hạn 01/04/2027; trên app tên "Du lịch")
    (code,) = [c for c, j in jars.items() if j.get("purpose") == "goal"]
    declared = jars[code]
    tet = UserGoal(jar=code, target_vnd=5_000_000, target_date="2027-02-05", target_before_date="2027-02-06")
    assert (declared["goal_vnd"], declared["goal_date"]) != (tet.target_vnd, tet.target_date)

    allocation = LocalAllocation(pipeline)
    env.svc.forecast = allocation
    lam = LocalLambda(env, pipeline)
    settings = AgentSettings.load({"YOFINA_GATEWAY_URL": "http://gateway.invalid/mcp"})
    try:
        # cảnh 5: lượt chat "để dành 5 triệu trước Tết" (lý do user_request, bản gốc là bản mới nhất), rồi "Dùng bản mới"
        tools = LambdaTools(lam, {"ledger": LEDGER, "planner": LEDGER, "knowledge": LEDGER, "forecast": FORECAST}, USER)
        chat = asyncio.run(
            build_roadmap(
                tools, _llm(Planner()), settings, TurnScope(settings.max_model_calls_per_turn),
                reason_code="user_request", user_goal=tet,
            )
        )  # fmt: skip
        assert chat.outcome is not None and chat.outcome.ok, chat.outcome
        proposed = chat.outcome.payload["data"]
        goal = {g["jar"]["code"]: g for g in proposed["goals"]}[code]
        assert (goal["target_vnd"], goal["target_date"]) == (tet.target_vnd, tet.target_date)
        r = handle_http(
            http_event("POST", f"/roadmap/versions/{proposed['version']}/decision", sub=USER, body={"decision": "adopt"}),
            env.svc,
        )
        assert r["statusCode"] == 200, r
        active = _tool(env, "planner___get_roadmap", which="active", user=USER)["data"]
        assert active["version"] == proposed["version"]

        # cảnh 6: nạp sao kê, PELT xác nhận, job sinh lại từ sự kiện behavior.changed
        upload_scene4(env, USER)
        events = FakeEvents()
        detector = Pipeline(
            ForecastRepo(env.db), make_settings(n_paths_full=600, n_paths_fast=400),
            ForecastEventPublisher("bus", events), clock=env.clock,
        )  # fmt: skip
        assert change.detect_and_store(detector, USER, env.clock.now).confirmed == ["an_uong"]
        assert pipeline.run_user(USER, trigger="event").status == "ok"
        (entry,) = events.entries
        event = parse_event(
            {"detail-type": entry["DetailType"], "source": entry["Source"], "detail": json.loads(entry["Detail"])}
        )
        planner = Planner()
        runner = RoadmapRunner(
            RoadmapRepo(env.db, 360),
            RoadmapSettings(LEDGER, FORECAST, "bus", 5, 65, 360, dict(zip(STAGES, (5, 25, 45, 65, 85), strict=True))),
            settings,
            lam,
            llm_factory=lambda: _llm(planner),
        )
        assert runner.process(event) == "done"
    finally:
        env.svc.forecast = None

    regen = _tool(env, "planner___get_roadmap", which="latest", user=USER)["data"]
    print("\n[cảnh 5→6] mục tiêu bản sinh lại:", json.dumps(regen["goals"], ensure_ascii=False))
    assert (regen["status"], regen["reason"]["code"], regen["based_on_version"]) == (
        "proposed", "behavior_changed", proposed["version"],
    )
    kept = {g["jar"]["code"]: g for g in regen["goals"]}[code]
    assert (kept["target_vnd"], kept["target_date"]) == (tet.target_vnd, tet.target_date)
    # model planner của job sinh lại thấy đúng mục tiêu đã dùng trong bảng phân bổ, không thấy mục tiêu khai ở hũ
    seen = json.dumps(planner.contexts[0]["context"]["allocation"], ensure_ascii=False)
    assert "5.000.000" in seen
    # mục tiêu vẫn không ghi vào hũ
    after = {j["code"]: j for j in _tool(env, "ledger___get_jar_balances", user=USER)["data"]["jars"]}[code]
    assert (after["goal_vnd"], after["goal_date"]) == (declared["goal_vnd"], declared["goal_date"])
    assert regen["app_date"] == ANCHOR.isoformat()
