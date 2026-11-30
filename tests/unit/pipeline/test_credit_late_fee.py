from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest

from yofina_forecast.credit import compute_credit_cost


@pytest.mark.parametrize(("rate", "expected"), [("5.25", 47250), ("10.5", 94500), ("15.75", 141750), ("21", 189000)])
def test_credit_cost_applies_sourced_late_rate_to_due_amount(rate, expected):
    result = compute_credit_cost(
        principal_vnd=900_000, due_date=date(2026, 12, 5), existing_due_vnd=0,
        product_label="Trả sau (mô phỏng)", line={"status": "active", "limit_vnd": 2_000_000, "outstanding_vnd": 0},
        fee=None, late_fee=SimpleNamespace(amount_vnd=None, rate_percent=Decimal(rate)),
    )
    assert result["late_penalty_vnd"] == expected


def test_credit_cost_returns_each_overdue_tier_for_card():
    tiers = [SimpleNamespace(amount_vnd=None, rate_percent=Decimal(rate), condition_note=note)
             for rate, note in [("5.25", "1–4 ngày"), ("21", "từ 15 ngày")]]
    result = compute_credit_cost(
        principal_vnd=900_000, due_date=date(2026, 12, 5), existing_due_vnd=0,
        product_label="Trả sau (mô phỏng)", line={"status": "active", "limit_vnd": 2_000_000, "outstanding_vnd": 0},
        fee=None, late_fees=tiers,
    )
    assert result["late_penalties"] == [
        {"condition_note": "1–4 ngày", "amount_vnd": 47250},
        {"condition_note": "từ 15 ngày", "amount_vnd": 189000},
    ]
