"""Keep a record of the predictions made in a session and export them.

Kept free of Streamlit so the export can be unit tested on its own
"""

import csv
import io

COLUMNS = (
    "time",
    "tenure",
    "monthly_charges",
    "contract",
    "tech_support",
    "paperless_billing",
    "churn_probability",
    "previous_model",
    "risk_tier",
    "recommendation",
)


def to_csv(records: list[dict]) -> str:
    """CSV text with a header row and one row per prediction, in COLUMNS order."""
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return buffer.getvalue()
