import pytest

from frontend_reference import is_unusual, load_reference, percentile_rank

UNIFORM = [float(i) for i in range(101)]


@pytest.mark.parametrize(
    ("value", "rank"), [(-5, 0), (0, 0), (30, 30), (30.5, 31), (100, 99), (500, 100)]
)
def test_rank_counts_share_below(value, rank):
    """On a uniform 0 to 100 grid the rank equals the value, clipped at the ends."""
    assert percentile_rank(value, UNIFORM) == rank


@pytest.mark.parametrize(
    ("value", "unusual"),
    [(0.5, True), (1, False), (50, False), (99, False), (99.5, True)],
)
def test_unusual_means_outside_middle_98_percent(value, unusual):
    """Values beyond the 1st and 99th percentile are flagged, the edges are not."""
    assert is_unusual(value, UNIFORM) is unusual


def test_saved_reference_matches_frontend_inputs():
    """The shipped file covers both numeric inputs with ordered percentiles."""
    reference = load_reference()

    assert reference["rows"] > 0
    for name in ("tenure", "monthly_charges"):
        percentiles = reference["percentiles"][name]
        assert len(percentiles) == 101
        assert percentiles == sorted(percentiles)
