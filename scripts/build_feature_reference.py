"""Save historic percentiles of the numeric inputs for the frontend.

The frontend compares what a user enters against these to show where a
customer sits and to flag unusual values. Rerun after the dataset changes:

    uv run scripts/build_feature_reference.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "input" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
OUT_PATH = ROOT / "models" / "feature_reference.json"

# Dataset column, keyed by the name the frontend uses
FEATURES = {"tenure": "tenure", "monthly_charges": "MonthlyCharges"}


HISTOGRAM_BINS = 24


def histogram(values: pd.Series) -> dict:
    """Bin edges and customer counts for one feature."""
    counts, edges = np.histogram(values, bins=HISTOGRAM_BINS)
    return {
        "edges": [round(float(e), 2) for e in edges],
        "counts": [int(c) for c in counts],
    }


def build_reference(df: pd.DataFrame) -> dict:
    """Row count, percentiles 0 to 100 and a histogram of each numeric feature."""
    levels = [i / 100 for i in range(101)]
    return {
        "rows": len(df),
        "percentiles": {
            name: [round(float(q), 2) for q in df[column].quantile(levels)]
            for name, column in FEATURES.items()
        },
        "histograms": {
            name: histogram(df[column]) for name, column in FEATURES.items()
        },
    }


if __name__ == "__main__":
    reference = build_reference(pd.read_csv(DATA_PATH))
    OUT_PATH.write_text(json.dumps(reference, indent=2) + "\n")
    print(f"Saved percentiles of {reference['rows']} customers to {OUT_PATH}")
