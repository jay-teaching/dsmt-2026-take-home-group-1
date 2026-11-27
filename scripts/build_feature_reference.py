"""Save historic percentiles of the numeric inputs for the frontend.

The frontend compares what a user enters against these to show where a
customer sits and to flag unusual values. Rerun after the dataset changes:

    uv run scripts/build_feature_reference.py
"""

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "input" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
OUT_PATH = ROOT / "models" / "feature_reference.json"

# Dataset column, keyed by the name the frontend uses
FEATURES = {"tenure": "tenure", "monthly_charges": "MonthlyCharges"}


def build_reference(df: pd.DataFrame) -> dict:
    """Percentiles 0 to 100 of each numeric feature, plus the row count."""
    levels = [i / 100 for i in range(101)]
    return {
        "rows": len(df),
        "percentiles": {
            name: [round(float(q), 2) for q in df[column].quantile(levels)]
            for name, column in FEATURES.items()
        },
    }


if __name__ == "__main__":
    reference = build_reference(pd.read_csv(DATA_PATH))
    OUT_PATH.write_text(json.dumps(reference, indent=2) + "\n")
    print(f"Saved percentiles of {reference['rows']} customers to {OUT_PATH}")
