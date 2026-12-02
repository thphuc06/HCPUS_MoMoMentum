"""Xuất số thật cho slide 5 từ engine `yofina_ml` (không gọi AWS, không gọi model). Chạy ở gốc repo:

    uv run python docs/submission/slides/engine_data.py docs/submission/slides/engine-data.json

Ví demo của Minh ở ngày neo 21/11/2026 (`POST /demo/reset`): hũ Ăn uống, tiền cơm 300.000 ₫ đến hạn 23/11, lương vào 05/12.
"""

import dataclasses
import json
import sys
from csv import DictReader
from datetime import date
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
for extra in ("data", "libs/yofina_core/src", "gateway/tools/ledger", "scripts"):
    sys.path.insert(0, str(REPO / extra))

import measure_scene4_pelt as m4  # noqa: E402
from personas import generate  # noqa: E402
from personas.six_jars import apply_demo_layout  # noqa: E402
from yofina_ledger.jar_layout import DEMO_LAYOUT  # noqa: E402
from yofina_ml import change as ch  # noqa: E402
from yofina_ml import forecast as fc  # noqa: E402
from yofina_ml import montecarlo as mc  # noqa: E402
from yofina_ml.calibration import calibrated_config  # noqa: E402
from yofina_ml.types import ForecastInputs, JarInput, ScheduledFlow  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
ANCHOR, PAYDAY, JAR = date(2026, 11, 21), date(2026, 12, 5), "an_uong"
SALARY_VND = 9_000_000  # lương của persona Minh

hist = m4.persona_history(layout="demo")
demo = apply_demo_layout(generate("minh", anchor=ANCHOR), DEMO_LAYOUT)
jar = next(j for j in demo.jars if j.code == JAR)
dues = [o for o in demo.obligations if o.pay_jar == JAR]
inputs = JarInput(
    JAR, "spending", int(jar.balance_vnd), float(jar.split_percent), hist.first_day,
    tuple(int(x) for x in hist.daily),
    inflows=(ScheduledFlow(PAYDAY, "salary", "Lương", int(SALARY_VND * float(jar.split_percent) / 100)),),
    outflows=tuple(ScheduledFlow(ANCHOR.replace(day=o.due_day), "obligation", o.name, o.amount_vnd) for o in dues),
)

# giữ lại các đường Monte Carlo mà engine vừa sinh
captured = {}
simulate = mc.simulate_balance_paths


def keep_paths(spec, cal, n, ss):
    captured["paths"] = simulate(spec, cal, n, ss)
    return captured["paths"]


mc.simulate_balance_paths = keep_paths
cfg = dataclasses.replace(calibrated_config(), n_paths=10_000, seed=0, probability_enabled=True)
res = fc.forecast_user(ForecastInputs(ANCHOR, 30, PAYDAY, (PAYDAY,), (inputs,), config=cfg, payday_day=PAYDAY.day)).jars[0]
paths = captured["paths"]
below = paths[:, :13] < 0  # 22/11 tới 04/12
run_out = np.bincount(below.argmax(1)[below.any(1)], minlength=13)
print("ngày cạn (P50):", res.summary.runout_date, "| đường cạn theo ngày từ 22/11:", run_out.tolist())

# đổi hành vi: thêm tệp sao kê mẫu hai tuần vào chuỗi chi của hũ
daily = hist.daily.copy()
sample = REPO / "frontend" / "public" / "samples" / "minh_sao_ke_2_tuan.csv"
for row in DictReader(sample.open(encoding="utf-8-sig")):
    dd, mm, yy = row["Ngày giao dịch"].split("/")
    daily[(date(int(yy), int(mm), int(dd)) - hist.first_day).days] += int(row["Số tiền ghi nợ"].replace(",", "") or 0)
params = ch.load_params()
series = ch.prepare_weekly(daily, params)
print("CUSUM:", ch.detect_suspect(series, params))
print("PELT:", ch.detect_confirmed(series, params))
print("PELT khi chưa nạp sao kê:", ch.detect_confirmed(ch.prepare_weekly(hist.daily, params), params))

days = res.days[:16]
out = {
    "bal": int(jar.balance_vnd),
    "dates": [str(x.date) for x in days],
    "paths": paths[:400, :16].round().astype(int).tolist(),
    "p": [[int(x.balance_p10_vnd), int(x.balance_p50_vnd), int(x.balance_p90_vnd)] for x in days],
    "run": run_out.tolist(),
    "weekly": ch.weekly_totals(daily).tolist(),
}
Path(sys.argv[1]).write_text(json.dumps(out), encoding="utf-8")
