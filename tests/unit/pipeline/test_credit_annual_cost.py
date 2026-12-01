from datetime import date
from types import SimpleNamespace

import pytest

from yofina_forecast.credit import compute_credit_cost


@pytest.mark.parametrize(("principal", "existing", "existing_fee", "schedule_fee", "expected"), [
    (1_200_000, 0, None, 33_000, 33),
    (1_200_000, 1_000_000, 33_000, 33_000, 18),
    (1_200_000, 1_000_000, 0, 33_000, None),
    (1_200_000, 1_000_000, 25_000, 33_000, 14),
])
def test_annual_cost_uses_actual_fee_and_principal(principal, existing, existing_fee, schedule_fee, expected):
    fee = SimpleNamespace(amount_vnd=schedule_fee, fee_type="monthly_service_fee", source_name="Biểu phí",
                          effective_from=date(2026, 3, 31))
    cost = compute_credit_cost(principal_vnd=principal, due_date=date(2026, 12, 5), existing_due_vnd=existing,
        existing_fee_vnd=existing_fee, product_label="Trả sau (mô phỏng)",
        line={"status": "active", "limit_vnd": 5_000_000, "outstanding_vnd": 0}, fee=fee)
    if expected is None:
        assert "annual_cost" not in cost
    else:
        assert cost["annual_cost"]["percent"] == expected
