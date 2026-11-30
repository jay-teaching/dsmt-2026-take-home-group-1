import pytest

from frontend_lib.frontend_risk import risk_tier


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


@pytest.mark.parametrize(
    ("probability", "tier"),
    [
        (0.2, "Low Risk"),
        (0.3, "Moderate Risk"),
        (0.8, "Moderate Risk"),
        (0.9, "High Risk"),
    ],
)
def test_custom_thresholds_move_the_bands(probability, tier):
    """Moving the cuts to 30% and 90% reassigns tiers accordingly."""
    assert risk_tier(probability, low_below=0.3, high_from=0.9) == tier


@pytest.mark.parametrize(("low", "high"), [(0.6, 0.4), (-0.1, 0.5), (0.5, 1.1)])
def test_invalid_thresholds_are_rejected(low, high):
    """Cuts must lie within 0 to 1 with the low cut not above the high cut."""
    with pytest.raises(ValueError, match="out of order"):
        risk_tier(0.5, low_below=low, high_from=high)
