"""Turn a churn probability into a cost-based outreach recommendation.

Kept free of Streamlit so the rules can be unit tested on their own
"""

from frontend_lib.frontend_payload import CONTRACTS

# Full length of each contract in months, used when the remaining months are unknown
CONTRACT_MONTHS = dict(zip(CONTRACTS, (1, 12, 24), strict=True))

OUTREACH_COST = 20.0  # dollars spent to contact or win back one customer
SUCCESS_RATE = 0.75  # share of contacted customers who then stay
VALUE_HORIZON = 12  # months of payments lost when a customer churns
CONTACT_WINDOW = 2  # contact when this many months or fewer are left


def expected_loss(
    probability: float, monthly_charges: float, horizon: int = VALUE_HORIZON
) -> float:
    """Revenue we expect to lose if we do nothing, in dollars."""
    return probability * monthly_charges * horizon


def break_even_probability(
    outreach_cost: float,
    monthly_charges: float,
    success_rate: float = SUCCESS_RATE,
    horizon: int = VALUE_HORIZON,
) -> float:
    """Churn probability above which outreach saves more than it costs.

    Can exceed 1, which means outreach never pays off for this customer
    """
    if not 0 < success_rate <= 1:
        raise ValueError(f"Success rate out of range: {success_rate}")
    return outreach_cost / (success_rate * monthly_charges * horizon)


def recommendation(
    probability: float,
    break_even: float,
    remaining_months: int,
    contact_window: int = CONTACT_WINDOW,
) -> str:
    """Whether to contact the customer, and when, given the contract left."""
    if probability <= break_even:
        return "Not worth contacting"
    if remaining_months <= contact_window:
        return "Contact now"
    wait = remaining_months - contact_window
    return f"Contact in {wait} month{'' if wait == 1 else 's'}"
