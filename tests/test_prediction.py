import os
import subprocess
import sys
from pathlib import Path

import joblib
from sklearn.pipeline import Pipeline

import prediction


def test_old_make_prediction_simple():
    """A simple test to check if old_make_prediction returns a float."""
    result = prediction.old_make_prediction(
        tenure=2, MonthlyCharges=12.3, TechSupport_yes=0
    )

    assert isinstance(result, float)


def test_new_make_prediction_simple():
    """A simple test to check if new_make_prediction returns a float."""

    new_result = prediction.new_make_prediction(
        tenure=2,
        MonthlyCharges=12.3,
        TechSupport_yes=0,
        one_year_contract=0,
        two_year_contract=0,
        PaperlessBilling=1,
    )
    assert isinstance(new_result, float)


def test_models_load_from_any_working_directory(tmp_path):
    """Importing prediction outside the repo root still finds the models."""
    root = Path(__file__).parents[1]
    result = subprocess.run(
        [sys.executable, "-c", "import prediction"],
        cwd=tmp_path,
        env=os.environ | {"PYTHONPATH": str(root)},
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 0, result.stderr


def test_old_model_file_matches_feature_order():
    """The old file is a dict whose scaler expects exactly FEATURE_ORDER."""
    bundle = joblib.load(prediction.MODELS_DIR / "telco_logistic_regression.joblib")

    assert set(bundle) == {"model", "scaler"}
    assert list(bundle["scaler"].feature_names_in_) == prediction.FEATURE_ORDER


def test_new_model_file_matches_feature_order():
    """The new file is a Pipeline that expects exactly NEW_FEATURE_ORDER."""
    pipeline = joblib.load(
        prediction.MODELS_DIR / "ext_telco_logistic_regression.joblib"
    )

    assert isinstance(pipeline, Pipeline)
    assert list(pipeline.feature_names_in_) == prediction.NEW_FEATURE_ORDER
