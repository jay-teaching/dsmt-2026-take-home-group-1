import csv
import io

import pytest

from frontend_lib.frontend_history import COLUMNS, to_csv

RECORD = {
    "time": "2026-11-27 19:30",
    "tenure": 12,
    "monthly_charges": 70.0,
    "contract": "One Year",
    "tech_support": True,
    "paperless_billing": False,
    "churn_probability": 0.24,
    "previous_model": 0.31,
    "risk_tier": "Low Risk",
    "recommendation": "Contact in 10 months",
}


def test_empty_history_still_has_header():
    """An export with no predictions is a valid CSV holding only the header."""
    assert to_csv([]).splitlines() == [",".join(COLUMNS)]


def test_records_round_trip_through_csv():
    """Each record becomes one row whose values read back unchanged as text."""
    rows = list(csv.DictReader(io.StringIO(to_csv([RECORD, RECORD]))))

    assert len(rows) == 2
    assert rows[0] == {key: str(value) for key, value in RECORD.items()}


def test_unknown_field_is_rejected():
    """A record with a field outside COLUMNS fails instead of silently dropping it."""
    with pytest.raises(ValueError):
        to_csv([RECORD | {"surprise": 1}])
