"""
Minimal Azure Functions predictor for the Telco churn models.
This module contains two functions, `old_make_prediction` and `new_make_prediction`, which can be used to make predictions using the old and new Telco churn models, respectively.
Each function takes keyword arguments corresponding to the features used in the respective model and returns the predicted probability of churn.

to futher deatils please refer to the dedicated NOTEBOOKS in the `notebooks` directory, which provide a comprehensive overview of the model training and evaluation process.
"""

from pathlib import Path

import joblib
import pandas as pd

# Resolved from this file, so the models load whatever the working directory
MODELS_DIR = Path(__file__).parent / "models"

# Edit this list to match the features used in your model
FEATURE_ORDER = ["tenure", "MonthlyCharges", "TechSupport_yes"]

BUNDLE = joblib.load(MODELS_DIR / "telco_logistic_regression.joblib")
MODEL, SCALER = BUNDLE["model"], BUNDLE["scaler"]


def old_make_prediction(**kwargs: float) -> float:
    """Make a churn prediction given the input features.

    Pass each feature in FEATURE_ORDER as a keyword argument, for example
    make_prediction(tenure=12, MonthlyCharges=70.5, TechSupport_yes=0).
    Adjust FEATURE_ORDER above according to the model definition.
    """
    # Extract features in the correct order
    try:
        args = [kwargs[feature] for feature in FEATURE_ORDER]
    except KeyError as e:
        raise ValueError(f"Missing feature: {e.args[0]}") from e

    # Format features for scaling
    features = pd.DataFrame([args], columns=FEATURE_ORDER)

    # Scale features with saved scaler
    scaled = SCALER.transform(features)

    # Predict with saved model
    prob = float(MODEL.predict_proba(scaled)[0, 1])

    # Output the probability
    print(f"Churn probability: {prob:.4f}")
    return prob


NEW_FEATURE_ORDER = [
    "tenure",
    "MonthlyCharges",
    "TechSupport_yes",
    "1year_contract",
    "2year_contract",
    "PaperlessBilling",
]
NEW_FEATURE_ARGUMENTS = {
    "tenure": "tenure",
    "MonthlyCharges": "MonthlyCharges",
    "TechSupport_yes": "TechSupport_yes",
    "1year_contract": "one_year_contract",
    "2year_contract": "two_year_contract",
    "PaperlessBilling": "PaperlessBilling",
}

# Unlike the old model's {"model", "scaler"} dict, the retraining notebook saves
# a scikit-learn Pipeline that scales and predicts in one step, so it is used
# whole rather than taken apart by step name
NEW_PIPELINE = joblib.load(MODELS_DIR / "ext_telco_logistic_regression.joblib")


def new_make_prediction(**kwargs: float) -> float:
    """Make a churn prediction given the input features USING THE NEW MODEL.

    Pass one_year_contract and two_year_contract as keyword arguments; these
    are mapped to the feature names expected by the model.
    """
    # Extract features in the correct order
    try:
        args = [kwargs[NEW_FEATURE_ARGUMENTS[feature]] for feature in NEW_FEATURE_ORDER]
    except KeyError as e:
        raise ValueError(f"Missing feature: {e.args[0]}") from e

    # Format features for the pipeline
    features = pd.DataFrame([args], columns=NEW_FEATURE_ORDER)

    # Scale and predict with the saved pipeline
    prob = float(NEW_PIPELINE.predict_proba(features)[0, 1])

    # Output the probability
    print(f"Churn probability: {prob:.4f}")
    return prob
