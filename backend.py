"""FastAPI backend that serves churn predictions from both Telco models.

Run it locally on port 4547 with:
    uv run fastapi dev backend.py --port 4547
"""

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from prediction import new_make_prediction, old_make_prediction


# Field names match those used in the model training
# Aliases are more user-friendly names for the API
class Customer(BaseModel):
    tenure: int
    MonthlyCharges: float = Field(alias="monthly")
    TechSupport_yes: int = Field(alias="techsupport")
    one_year_contract: int = Field(alias="1year_contract")
    two_year_contract: int = Field(alias="2year_contract")
    PaperlessBilling: int = Field(alias="PaperlessBilling")


class Customer_old(BaseModel):
    tenure: int
    MonthlyCharges: float = Field(alias="monthly")
    TechSupport_yes: int = Field(alias="techsupport")


app = FastAPI()


@app.post("/predict")
def predict(customer: Customer):
    """Make a churn prediction for a customer."""
    prediction = new_make_prediction(**customer.model_dump())
    return {"prediction": prediction}


@app.post("/predict_old")
def predict_old(customer: Customer_old):
    """Make a churn prediction for a customer."""
    prediction = old_make_prediction(**customer.model_dump())
    return {"prediction": prediction}


@app.post("/predict_both")
def predict_both(customer: Customer):
    """Make churn predictions with both models for a customer."""
    customer_features = customer.model_dump()
    old_prediction = old_make_prediction(
        tenure=customer_features["tenure"],
        MonthlyCharges=customer_features["MonthlyCharges"],
        TechSupport_yes=customer_features["TechSupport_yes"],
    )
    new_prediction = new_make_prediction(**customer_features)
    return {
        "old_prediction": old_prediction,
        "new_prediction": new_prediction,
    }


@app.get("/schema")
def predict_schema():
    """Describe the expected fields for /predict."""
    return Customer.model_json_schema()


@app.get("/health")
def health_check():
    """Return 200 if both models can predict, otherwise 503."""
    try:
        old_test_prediction = old_make_prediction(
            tenure=0,
            MonthlyCharges=0,
            TechSupport_yes=0,
        )
        new_test_prediction = new_make_prediction(
            tenure=0,
            MonthlyCharges=0,
            TechSupport_yes=0,
            one_year_contract=0,
            two_year_contract=0,
            PaperlessBilling=0,
        )

        return {
            "status": "healthy",
            "api": "running",
            "model": "working",
            "old_test_prediction": old_test_prediction,
            "new_test_prediction": new_test_prediction,
        }

    except (AttributeError, TypeError, ValueError) as e:
        # 503 so callers that only look at the status code, such as the
        # frontend badge, see a broken model as unavailable
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "api": "running",
                "model": "error",
                "error": str(e),
            },
        )
