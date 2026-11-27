"""Translate a churn probability into the risk tier shown on the page.

Kept free of Streamlit so the thresholds can be unit tested on their own
"""

LOW_BELOW = 0.4
HIGH_FROM = 0.6


def risk_tier(probability: float) -> str:
    """Risk tier for a churn probability: low below 40%, high from 60%."""
    if not 0 <= probability <= 1:
        raise ValueError(f"Probability out of range: {probability}")
    if probability < LOW_BELOW:
        return "Low Risk"
    if probability < HIGH_FROM:
        return "Moderate Risk"
    return "High Risk"
