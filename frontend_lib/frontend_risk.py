"""Translate a churn probability into the risk tier shown on the page.

Kept free of Streamlit so the thresholds can be unit tested on their own
"""

LOW_BELOW = 0.4
HIGH_FROM = 0.6


def risk_tier(
    probability: float, low_below: float = LOW_BELOW, high_from: float = HIGH_FROM
) -> str:
    """Risk tier for a churn probability, low below one cut and high from another.

    The cuts default to 40% and 60% and can be moved from the settings sidebar
    """
    if not 0 <= probability <= 1:
        raise ValueError(f"Probability out of range: {probability}")
    if not 0 <= low_below <= high_from <= 1:
        raise ValueError(f"Thresholds out of order: {low_below}, {high_from}")
    if probability < low_below:
        return "Low Risk"
    if probability < high_from:
        return "Moderate Risk"
    return "High Risk"
