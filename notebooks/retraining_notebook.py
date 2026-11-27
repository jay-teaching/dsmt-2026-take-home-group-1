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
    * `TechSupport` : if the customer has received tech support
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

    - **`TechSupport`**: Indicates whether the customer subscribes to technical support (1 = Yes, 0 = No).
      *Intuition:* Customers without technical support may be more likely to churn due to unresolved technical issues or a less satisfactory customer experience.

    - **`1_year_contract`**: Indicates whether the customer has a one-year contract (1 = Yes, 0 = No).
      *Intuition:* A one-year commitment may reduce churn compared to a month-to-month contract by encouraging customer retention.

    - **`2_year_contract`**: Indicates whether the customer has a two-year contract (1 = Yes, 0 = No).
      *Intuition:* Longer contractual commitments may significantly reduce churn by increasing customer retention and limiting opportunities to cancel.

    - **`PaperlessBilling`**: Indicates whether the customer receives paper bills (1 = Yes, 0 = No).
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

    X_train_new = df_final[new_features]
    y_train = df_final["Churn_dummy"]

    # Create model
    new_model = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("model", LogisticRegression(solver="newton-cholesky")),
        ]
    )

    # Train the pipeline
    new_model.fit(X_train_new, y_train)

    # Train NEw model
    y_pred_new = new_model.predict(X_train_new)
    y_proba_new = new_model.predict_proba(X_train_new)[:, 1]

    print(y_proba_new)
    return (
        accuracy_score,
        f1_score,
        joblib,
        new_model,
        precision_score,
        recall_score,
        roc_auc_score,
        y_pred_new,
        y_proba_new,
        y_train,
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
    accuracy_score,
    df_final,
    f1_score,
    joblib,
    pd,
    precision_score,
    recall_score,
    roc_auc_score,
    y_pred_new,
    y_proba_new,
    y_train,
):
    # Import old model and scaler
    telco_logistic_regression = joblib.load(
        MODELS_DIR / "telco_logistic_regression.joblib"
    )

    old_model = telco_logistic_regression["model"]
    old_scaler = telco_logistic_regression["scaler"]

    # Prepare data
    X_train_old = old_scaler.transform(
        df_final[["tenure", "MonthlyCharges", "TechSupport_yes"]]
    )

    # Predict with old model
    y_pred_old = old_model.predict(X_train_old)
    y_proba_old = old_model.predict_proba(X_train_old)[:, 1]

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
                "Accuracy": accuracy_score(y_train, y_pred),
                "Precision": precision_score(y_train, y_pred),
                "Recall": recall_score(y_train, y_pred),
                "F1-score": f1_score(y_train, y_pred),
                "ROC-AUC": roc_auc_score(y_train, y_proba),
            }
        )

    results_df = pd.DataFrame(results)

    print(results_df.round(3))
    # 0.793
    # 0.639
    # 0.511
    # 0.568
    # 0.833
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Conclusion :
    - New model recall is significatively higher than the old model
    - Accuracy and precision are similar to the previous model
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Export new model
    """)
    return


@app.cell
def _(MODELS_DIR, joblib, new_model, y_train):
    import json
    from datetime import date

    MODELS_DIR.mkdir(exist_ok=True)

    joblib.dump(new_model, MODELS_DIR / "ext_telco_logistic_regression.joblib")

    # The model card is rewritten on every export so the frontend always shows
    # when the model was trained and on how much data
    model_card = {
        "model": "Logistic regression, six features",
        "trained_on": date.today().isoformat(),
        "training_rows": len(y_train),
        "features": list(new_model.feature_names_in_),
        "dataset": "IBM Telco Customer Churn sample",
    }
    (MODELS_DIR / "model_card.json").write_text(json.dumps(model_card, indent=2) + "\n")

    print("Pipeline and model card successfully exported!")
    return


if __name__ == "__main__":
    app.run()
