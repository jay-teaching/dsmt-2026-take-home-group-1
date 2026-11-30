"""Compare entered values with the historic customer base.

Reads the percentiles saved by scripts/build_feature_reference.py. Kept
free of Streamlit so the comparisons can be unit tested on their own
"""

import json
from pathlib import Path

REFERENCE_PATH = Path(__file__).parents[1] / "models" / "feature_reference.json"


def load_reference(path: Path = REFERENCE_PATH) -> dict:
    """Row count and percentiles 0 to 100 for each numeric feature."""
    return json.loads(path.read_text())


def percentile_rank(value: float, percentiles: list[float]) -> int:
    """Share of historic customers, in percent, with a lower value."""
    below = sum(q < value for q in percentiles)
    return round(100 * below / len(percentiles))


def is_unusual(value: float, percentiles: list[float]) -> bool:
    """Whether the value lies outside the middle 98% of historic customers."""
    return value < percentiles[1] or value > percentiles[99]
