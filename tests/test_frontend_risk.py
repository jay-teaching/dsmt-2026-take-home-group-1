import pytest

from frontend_risk import risk_tier


@pytest.mark.parametrize(
    ("probability", "tier"),
    [
        (0.0, "Low Risk"),
        (0.39, "Low Risk"),
        (0.4, "Moderate Risk"),
        (0.59, "Moderate Risk"),
        (0.6, "High Risk"),
        (1.0, "High Risk"),
    ],
)
def test_tier_matches_band(probability, tier):
    """Each band includes its lower edge and excludes its upper edge."""
    assert risk_tier(probability) == tier


@pytest.mark.parametrize("probability", [-0.01, 1.01])
def test_out_of_range_probability_is_rejected(probability):
    """A probability outside 0 to 1 is a bug upstream and fails loudly."""
    with pytest.raises(ValueError, match="out of range"):
        risk_tier(probability)
