# Models

Both models are `scikit-learn` logistic regressions trained on the IBM Telco Customer Churn sample (`input/WA_Fn-UseC_-Telco-Customer-Churn.csv`).

| | Three-feature | Six-feature |
|---|---|---|
| Served by | `/predict_old` | `/predict` |
| Notebook | `notebooks/telco_marimo.py` | `notebooks/retraining_notebook.py` |
| File | `models/telco_logistic_regression.joblib` | `models/ext_telco_logistic_regression.joblib` |
| Format | Model and scaler saved together | One `Pipeline` (scaler and model in one object) |

## Features

| Feature | Meaning | Three | Six |
|---|---|:-:|:-:|
| `tenure` | Months the customer has stayed | ✓ | ✓ |
| `MonthlyCharges` | Amount charged per month | ✓ | ✓ |
| `TechSupport_yes` | Has tech support | ✓ | ✓ |
| `1year_contract` | One-year contract | | ✓ |
| `2year_contract` | Two-year contract | | ✓ |
| `PaperlessBilling` | Receives bills by email, not post | | ✓ |

## Comparison

The retraining notebook scores both models on the same 1,407 held-out customers that neither was trained on, then refits on every row for export.

| Metric | Three-feature | Six-feature |
|---|---|---|
| Recall | 0.481 | 0.519 |
| ROC-AUC | 0.818 | 0.827 |

The six-feature model's gain is modest.

## Model card

Every export also writes `models/model_card.json`, which the settings sidebar shows, so the training date, row count (7,032) and feature list always match the model in use. See [Development](development.md#other-commands) for the retraining commands.
