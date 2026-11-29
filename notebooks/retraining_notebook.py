import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Training a new model on telco data to predict churn

    This notebook aims to construct a new prediction model using logistic regression to predict churn of telco customer.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Data exploration
    """)
    return


@app.cell
def _():
    from pathlib import Path

    import marimo as mo
    import numpy as np
    import pandas as pd

    # Resolve paths from the notebook location so the notebook runs on any OS
    # and from any working directory
    ROOT = Path(__file__).resolve().parents[1]
    DATA_PATH = ROOT / "input" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
    MODELS_DIR = ROOT / "models"

    df = pd.read_csv(DATA_PATH)
    print(df.info())
    print(df.head(5))
    return MODELS_DIR, df, mo, np, pd


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Identify relevant features
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Features already used :

    * `tenure` : is equal to the number of months the customer uses the service
    * `TechSupport` : if the customer subscribes to the tech support add-on
    * `MonthlyCharges` : the price paid for the customer every month
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Potential features to add :

    ### Features selection and intuition

    - **`Contract`** : Type of contract subscribed to by the customer.
      *Intuition:* Customer subscription behaviour may vary depending on the length of their contractual commitment.

    - **`TotalCharges / tenure`** : Average amount paid by the customer per month over their subscription period.
      *Intuition:* This feature may capture historical spending behaviour and provide information about the customer's average subscription cost.

    - **`PaperlessBilling`** : Indicates whether the customer receives paperless (electronic) bills or paper bills.
      *Intuition:* Billing preferences may be associated with different customer behaviours and levels of engagement.

    - **`PaymentMethod`** : Payment method used by the customer.
      *Intuition:* Customer behaviour and churn probability may vary depending on the payment method used.
    """)
    return


@app.cell
def _():
    pot_features = ["Contract", "TotalCharges", "PaperlessBilling", "PaymentMethod"]
    old_features = ["tenure", "TechSupport", "MonthlyCharges"]
    pot_and_old_features = pot_features + old_features
    print(pot_and_old_features)
    return (pot_and_old_features,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Data Cleaning
    """)
    return


@app.cell
def _(df, pot_and_old_features):
    df[pot_and_old_features].isna().sum()
    return


@app.cell
def _(df, np, pd):

    df_clean = df.copy()

    # Convert TotalCharges to numerical values
    df_clean["TotalCharges"] = pd.to_numeric(df_clean["TotalCharges"], errors="coerce")

    # Remove missing values
    df_clean = df_clean.dropna(subset=["TotalCharges"]).copy()

    # Create dummy variables for Contract
    df_clean = pd.get_dummies(
        df_clean, columns=["Contract"], drop_first=True, dtype=int
    ).rename(
        columns={
            "Contract_One year": "1year_contract",
            "Contract_Two year": "2year_contract",
        }
    )

    # Encode PaperlessBilling
    df_clean["is_paperless_billing"] = 0
    df_clean.loc[df_clean["PaperlessBilling"] == "Yes", "is_paperless_billing"] = 1

    # Encode TechSupport
    df_clean["TechSupport_dummy"] = 0
    df_clean.loc[df_clean["TechSupport"] == "Yes", "TechSupport_dummy"] = 1

    # Create dummy variables for PaymentMethod
    payment_dummies = pd.get_dummies(
        df_clean["PaymentMethod"], drop_first=True, dtype=int
    )
    payment_dummies.columns = ["payment_credit", "payment_electronic", "payment_mailed"]
    df_clean = pd.concat([df_clean, payment_dummies], axis=1)

    # Create historical average monthly charges
    df_clean["hist_MonthlyCharges"] = df_clean["TotalCharges"] / df_clean[
        "tenure"
    ].replace(0, np.nan)

    # Encode Churn
    df_clean["Churn_dummy"] = 0
    df_clean.loc[df_clean["Churn"] == "Yes", "Churn_dummy"] = 1

    # Create final dataset for Logistic Regression
    df_final = df_clean[
        [
            "tenure",
            "TechSupport_dummy",
            "MonthlyCharges",
            "1year_contract",
            "2year_contract",
            "hist_MonthlyCharges",
            "is_paperless_billing",
            "payment_credit",
            "payment_electronic",
            "payment_mailed",
            "Churn_dummy",
        ]
    ].copy()

    df_final = df_final.rename(
        columns={
            "is_paperless_billing": "PaperlessBilling",
            "TechSupport_dummy": "TechSupport_yes",
        }
    )

    print(df_final.head(20))
    return (df_final,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Features revelancy analysis
    """)
    return


@app.cell
def _(df_final):
    import matplotlib.pyplot as plt
    import seaborn as sns

    # Compute correlation matrix
    corr_matrix = df_final.corr()

    # Plot heatmap
    plt.figure(figsize=(10, 7))

    sns.heatmap(
        corr_matrix, annot=True, cmap="coolwarm", fmt=".2f", center=0, linewidths=0.5
    )

    plt.title("Correlation Matrix - Telco Churn")
    plt.tight_layout()
    plt.show()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Model design

    ### Variables used :

    ### Selected Features and Business Intuition

    - **`tenure`**: Number of months the customer has been subscribed to the service.
      *Intuition:* Customers with shorter subscription histories may be more likely to churn, as they have not yet developed strong loyalty.

    - **`MonthlyCharges`**: Amount charged to the customer each month.
      *Intuition:* Higher monthly charges may increase churn probability if customers perceive the service as too expensive compared to its value.

    - **`TechSupport_yes`**: Indicates whether the customer subscribes to technical support (1 = Yes, 0 = No).
      *Intuition:* Customers without technical support may be more likely to churn due to unresolved technical issues or a less satisfactory customer experience.

    - **`1year_contract`**: Indicates whether the customer has a one-year contract (1 = Yes, 0 = No).
      *Intuition:* A one-year commitment may reduce churn compared to a month-to-month contract by encouraging customer retention.

    - **`2year_contract`**: Indicates whether the customer has a two-year contract (1 = Yes, 0 = No).
      *Intuition:* Longer contractual commitments may significantly reduce churn by increasing customer retention and limiting opportunities to cancel.

    - **`PaperlessBilling`**: Indicates whether the customer receives paperless (electronic) bills instead of paper bills (1 = paperless, 0 = paper).
      *Intuition:* Paperless billing may be associated with different customer behaviours and levels of engagement, potentially influencing churn probability.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### New model Training :
    """)
    return


@app.cell
def _(df_final):
    import joblib
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import (
        accuracy_score,
        f1_score,
        precision_score,
        recall_score,
        roc_auc_score,
    )
    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler

    # Define features to add in the new  model
    new_features = [
        "tenure",
        "MonthlyCharges",
        "TechSupport_yes",
        "1year_contract",
        "2year_contract",
        "PaperlessBilling",
    ]

    X_new = df_final[new_features]
    y = df_final["Churn_dummy"]

    # Same 80/20 split and seed as notebooks/telco_marimo.py, which trained
    # the old model. Both notebooks keep the same rows in the same order, so
    # the test set holds the same customers that neither model has seen
    X_train_new, X_test_new, y_train, y_test = train_test_split(
        X_new, y, test_size=0.20, stratify=y, random_state=42
    )

    # Create model
    new_model = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("model", LogisticRegression(solver="newton-cholesky")),
        ]
    )

    # Train on the training set only
    new_model.fit(X_train_new, y_train)

    # Score the held-out test set
    y_pred_new = new_model.predict(X_test_new)
    y_proba_new = new_model.predict_proba(X_test_new)[:, 1]

    print(f"Trained on {len(y_train)} customers, tested on {len(y_test)}")
    return (
        X_new,
        X_test_new,
        accuracy_score,
        f1_score,
        joblib,
        new_model,
        precision_score,
        recall_score,
        roc_auc_score,
        y,
        y_pred_new,
        y_proba_new,
        y_test,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Comparison to the old model
    """)
    return


@app.cell
def _(
    MODELS_DIR,
    X_test_new,
    accuracy_score,
    f1_score,
    joblib,
    pd,
    precision_score,
    recall_score,
    roc_auc_score,
    y_pred_new,
    y_proba_new,
    y_test,
):
    # Import old model and scaler
    telco_logistic_regression = joblib.load(
        MODELS_DIR / "telco_logistic_regression.joblib"
    )

    old_model = telco_logistic_regression["model"]
    old_scaler = telco_logistic_regression["scaler"]

    # Prepare the same held-out customers for the old model
    X_test_old = old_scaler.transform(
        X_test_new[["tenure", "MonthlyCharges", "TechSupport_yes"]]
    )

    # Predict with old model
    y_pred_old = old_model.predict(X_test_old)
    y_proba_old = old_model.predict_proba(X_test_old)[:, 1]

    # compares model performances
    models = {
        "New Model": (y_pred_new, y_proba_new),
        "Old Model": (y_pred_old, y_proba_old),
    }

    results = []

    for name, (y_pred, y_proba) in models.items():
        results.append(
            {
                "Model": name,
                "Accuracy": accuracy_score(y_test, y_pred),
                "Precision": precision_score(y_test, y_pred),
                "Recall": recall_score(y_test, y_pred),
                "F1-score": f1_score(y_test, y_pred),
                "ROC-AUC": roc_auc_score(y_test, y_proba),
            }
        )

    results_df = pd.DataFrame(results)

    print(results_df.round(3))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Conclusion, on the 1,407 held-out customers neither model was trained on:
    - The new model catches more churners: recall rises from 0.481 to 0.519
    - It ranks customers slightly better: ROC-AUC 0.827 against 0.818, F1 0.557 against 0.546
    - In exchange it raises a few more false alarms: accuracy 0.780 against 0.787, precision 0.601 against 0.632
    - The gain is modest. For churn, missing a leaving customer usually costs more than a false alarm, so the higher recall makes the new model the better choice
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Export new model
    """)
    return


@app.cell
def _(MODELS_DIR, X_new, joblib, new_model, y):
    import json
    from datetime import date

    from sklearn.base import clone

    MODELS_DIR.mkdir(exist_ok=True)

    # The test set has done its job of scoring the method, so the shipped
    # model is refitted with the same settings on every customer
    final_model = clone(new_model).fit(X_new, y)

    joblib.dump(final_model, MODELS_DIR / "ext_telco_logistic_regression.joblib")

    # The model card is rewritten on every export so the frontend always shows
    # when the model was trained and on how much data
    model_card = {
        "model": "Logistic regression, six features",
        "trained_on": date.today().isoformat(),
        "training_rows": len(y),
        "features": list(final_model.feature_names_in_),
        "dataset": "IBM Telco Customer Churn sample",
    }
    (MODELS_DIR / "model_card.json").write_text(json.dumps(model_card, indent=2) + "\n")

    print("Pipeline and model card successfully exported!")
    return


if __name__ == "__main__":
    app.run()
