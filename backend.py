from fastapi import FastAPI
from pydantic import BaseModel, Field

from prediction import make_prediction


class PredictionRequest(BaseModel):
    """
    input ranges determined by data the model trained on:

    MonthlyCharges range
    min:18.25 max:118.75

    tenure range
    min:1 max:72
    """

    tenure: int = Field(ge=1, le=120)
    monthly_charges: float = Field(gt=18, le=500)
    has_tech_support: bool


app = FastAPI()


@app.get("/health")
def send_health_status():
    return {"health_status": "OK"}


@app.post("/model/predict")
def predict_churn(prediction_request: PredictionRequest):
    prediction_result = make_prediction(
        tenure=prediction_request.tenure,
        MonthlyCharges=prediction_request.monthly_charges,
        TechSupport_yes=int(prediction_request.has_tech_support),
    )
    return {"churn_prediction": prediction_result}
