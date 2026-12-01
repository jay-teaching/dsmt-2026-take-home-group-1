import pytest

from frontend_lib.frontend_cost import (
    CONTRACT_MONTHS,
    break_even_probability,
    expected_loss,
    recommendation,
)
from frontend_lib.frontend_payload import CONTRACTS


def test_every_contract_has_a_full_term():
    """Each contract the form offers maps to its length: 1, 12 and 24 months."""
    assert [CONTRACT_MONTHS[c] for c in CONTRACTS] == [1, 12, 24]


def test_expected_loss_is_probability_times_value():
    """A 50% risk on $70 a month over 12 months puts $420 at risk."""
    assert expected_loss(0.5, 70.0, horizon=12) == pytest.approx(420.0)


def test_break_even_balances_cost_and_saving():
    """At the break-even probability the expected saving equals the outreach cost."""
    p = break_even_probability(20.0, 70.0, success_rate=0.75, horizon=12)

    assert p * 0.75 * expected_loss(1.0, 70.0, horizon=12) == pytest.approx(20.0)


def test_cheaper_customers_need_a_higher_risk():
    """The lower the monthly payment, the higher the risk before outreach pays."""
    assert break_even_probability(20.0, 20.0) > break_even_probability(20.0, 100.0)


@pytest.mark.parametrize("rate", [0, 1.5])
def test_invalid_success_rate_is_rejected(rate):
    """A success rate must lie above 0 and at most 1."""
    with pytest.raises(ValueError, match="out of range"):
        break_even_probability(20.0, 70.0, success_rate=rate)


@pytest.mark.parametrize(
    ("probability", "remaining", "action"),
    [
        (0.10, 1, "Not worth contacting"),
        (0.20, 1, "Not worth contacting"),
        (0.21, 1, "Contact now"),
        (0.50, 2, "Contact now"),
        (0.50, 3, "Contact in 1 month"),
        (0.50, 24, "Contact in 22 months"),
    ],
)
def test_recommendation_follows_threshold_then_contract(probability, remaining, action):
    """Below break-even we wait, otherwise the remaining contract sets the timing."""
    assert recommendation(probability, 0.20, remaining) == action
