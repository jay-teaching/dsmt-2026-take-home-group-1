import os

import requests
import streamlit as st

from frontend_payload import CONTRACTS, build_payload

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.title("Telco Churn Predictor")

tenure = st.number_input("Tenure (months)", min_value=1, max_value=120, value=12)
monthly_charges = st.number_input(
    "Monthly charges", min_value=18.25, max_value=500.0, value=70.0
)
has_tech_support = st.checkbox("Has tech support")
contract = st.selectbox("Contract", CONTRACTS)
paperless_billing = st.checkbox("Paperless billing")

if st.button("Predict"):
    response = requests.post(
        f"{BACKEND_URL}/predict",
        json=build_payload(
            tenure=tenure,
            monthly_charges=monthly_charges,
            has_tech_support=has_tech_support,
            contract=contract,
            paperless_billing=paperless_billing,
        ),
        timeout=10,
    )
    if response.ok:
        probability = response.json()["prediction"]
        st.metric("Churn probability", f"{probability:.1%}")
    else:
        st.error(f"Backend error {response.status_code}: {response.text}")
