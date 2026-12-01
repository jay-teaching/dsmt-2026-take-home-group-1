import json
import os
from datetime import datetime
from pathlib import Path

import altair as alt
import requests
import streamlit as st

from frontend_lib.frontend_cost import (
    CONTRACT_MONTHS,
    OUTREACH_COST,
    SUCCESS_RATE,
    VALUE_HORIZON,
    break_even_probability,
    expected_loss,
    recommendation,
)
from frontend_lib.frontend_history import to_csv
from frontend_lib.frontend_payload import CONTRACTS, build_payload
from frontend_lib.frontend_reference import is_unusual, load_reference, percentile_rank
from frontend_lib.frontend_risk import HIGH_FROM, LOW_BELOW, risk_tier

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
MODEL_CARD = Path(__file__).parent / "models" / "model_card.json"
HEALTH_POLL_SECONDS = 3

st.set_page_config(page_title="churn outlook", layout="centered")

if "predictions" not in st.session_state:
    st.session_state.predictions = []
predictions = st.session_state.predictions

st.sidebar.header("Settings")
low_cut, high_cut = st.sidebar.slider(
    "Moderate Risk range",
    min_value=0,
    max_value=100,
    value=(round(LOW_BELOW * 100), round(HIGH_FROM * 100)),
    format="%d%%",
)
# Colour the slider track by tier: yellow for low, orange for moderate, red for high
st.html(
    "<style>"
    '[data-testid="stSidebar"] [data-testid="stSlider"] [role="group"] > div > div:first-child'
    "{background-image: linear-gradient(to right,"
    f"#d9a92e {low_cut}%, #cc6e2a {low_cut}% {high_cut}%, #a8322d {high_cut}%)"
    " !important}"
    "</style>"
)
outreach_cost = st.sidebar.number_input(
    "Outreach cost, $", min_value=0.0, value=OUTREACH_COST, step=5.0
)
success_rate = st.sidebar.number_input(
    "Success rate, %", min_value=1, max_value=100, value=round(SUCCESS_RATE * 100)
)
value_horizon = st.sidebar.number_input(
    "Value horizon, months", min_value=1, max_value=120, value=VALUE_HORIZON
)


def backend_is_up() -> bool:
    """Whether the prediction API answers its health check right now."""
    try:
        return requests.get(f"{BACKEND_URL}/health", timeout=2).ok
    except requests.RequestException:
        return False


@st.fragment(run_every=HEALTH_POLL_SECONDS)
def wait_for_backend() -> None:
    """Show the starting badge and recheck on a timer, rerunning the page once up."""
    if backend_is_up():
        st.rerun()
    st.badge("Model starting", color="orange")


if backend_is_up():
    st.badge("Model online", color="green")
else:
    wait_for_backend()

st.title("Churn Prediction")
st.write("Please filll in customer details below to check the churn probability.")


def line_item(label: str, note: str):
    """Lay out one bill line: description on the left, value on the right."""
    left, right = st.columns([3, 2], vertical_alignment="center")
    left.markdown(f"{label}  \n:gray[{note}]")
    return right


def toggle_item(label: str, on_note: str, off_note: str) -> bool:
    """A yes or no bill line whose description follows the toggle state."""
    left, right = st.columns([3, 2], vertical_alignment="center")
    is_on = right.toggle(label, label_visibility="collapsed")
    left.markdown(f"{label}  \n:gray[{on_note if is_on else off_note}]")
    return is_on


def render_risk_score(probability: float, previous: float) -> None:
    """Show the churn risk score, a 0 to 100 bar, its tier and the old model."""
    st.metric("churn probability", f"{probability:.1%}")
    st.progress(probability)
    st.caption(risk_tier(probability, low_cut / 100, high_cut / 100))
    st.caption(f"The previous three-feature model estimated {previous:.1%}.")


with st.container(border=True):
    st.markdown("`Account Details:`")
    tenure = line_item("Tenure", "Months").number_input(
        "months with us",
        min_value=1,
        max_value=120,
        value=12,
        label_visibility="collapsed",
    )
    monthly_charges = line_item(
        "Monthly Payment", "Charged per month, in $"
    ).number_input(
        "monthly plan",
        min_value=18.25,
        max_value=500.0,
        value=70.0,
        label_visibility="collapsed",
    )
    contract = line_item("Contract", "Commitment Term").selectbox(
        "contract", CONTRACTS, label_visibility="collapsed"
    )
    full_term = CONTRACT_MONTHS[contract]
    remaining_months = line_item(
        "Remaining Contract", "Months left, empty means full term"
    ).number_input(
        "remaining contract",
        min_value=1,
        max_value=full_term,
        value=None,
        placeholder=f"{full_term}",
        label_visibility="collapsed",
    )
    has_tech_support = toggle_item(
        "Has Tech Support",
        "Selected: Yes, Add-on included",
        "Selected: No, no tech support add-on",
    )
    paperless_billing = toggle_item(
        "Uses Paperless Billing",
        "Selected: Yes, bills sent by email",
        "Selected: No, bills by post",
    )

reference = st.cache_data(load_reference)()
history = reference["percentiles"]
st.caption(
    f"Compared with {reference['rows']:,} historic customers, tenure is higher "
    f"than {percentile_rank(tenure, history['tenure'])}% and monthly payment "
    f"higher than {percentile_rank(monthly_charges, history['monthly_charges'])}%."
)


def distribution_chart(histogram: dict, value: float, unit: str) -> alt.LayerChart:
    """Historic customers as a histogram, with a line at the entered value."""
    edges, counts = histogram["edges"], histogram["counts"]
    bars = [
        {"start": start, "end": end, "customers": count}
        for start, end, count in zip(edges, edges[1:], counts, strict=False)
    ]
    histogram_layer = alt.Chart(
        alt.Data(values=bars), mark=alt.MarkDef(type="bar", color="#cfc6b4")
    ).encode(
        x=alt.X("start:Q", title=unit),
        x2="end:Q",
        y=alt.Y("customers:Q", title="customers"),
        y2=alt.datum(0),
    )
    selected_layer = alt.Chart(
        alt.Data(values=[{"value": value}]),
        mark=alt.MarkDef(type="rule", color="#7a2230", strokeWidth=2),
    ).encode(x="value:Q")
    return alt.LayerChart(layer=[histogram_layer, selected_layer], height=200)


tenure_bubble, payment_bubble = st.columns(2)
with tenure_bubble.popover("Tenure distribution", icon=":material/bar_chart:"):
    st.altair_chart(
        distribution_chart(reference["histograms"]["tenure"], tenure, "months")
    )
with payment_bubble.popover("Payment distribution", icon=":material/bar_chart:"):
    st.altair_chart(
        distribution_chart(
            reference["histograms"]["monthly_charges"], monthly_charges, "$ per month"
        )
    )

for name, value, unit, key in (
    ("Tenure", tenure, "months", "tenure"),
    ("Monthly payment", monthly_charges, "$", "monthly_charges"),
):
    percentiles = history[key]
    if is_unusual(value, percentiles):
        st.warning(
            f"{name} of {value:g} {unit} is unusual: 98% of historic customers "
            f"lie between {percentiles[1]:g} and {percentiles[99]:g}. "
            "Treat the prediction with care."
        )


def render_recommendation(probability: float) -> str:
    """Show whether outreach pays off for this customer, and when to make it."""
    break_even = break_even_probability(
        outreach_cost, monthly_charges, success_rate / 100, value_horizon
    )
    action = recommendation(probability, break_even, remaining_months or full_term)
    loss = expected_loss(probability, monthly_charges, value_horizon)
    st.markdown(f"**{action}**")
    if break_even < 1:
        threshold = f"Worth contacting above {break_even:.0%} churn probability."
    else:
        threshold = "Outreach costs more than it can save, even at 100% churn."
    st.caption(f"Expected loss ${loss:,.0f} without outreach. {threshold}")
    return action


if st.button("Predict", type="primary"):
    payload = build_payload(
        tenure=tenure,
        monthly_charges=monthly_charges,
        has_tech_support=has_tech_support,
        contract=contract,
        paperless_billing=paperless_billing,
    )
    try:
        response = requests.post(
            f"{BACKEND_URL}/predict_both", json=payload, timeout=10
        )
    except requests.RequestException:
        st.warning("The model is still starting. Try again in a few seconds.")
    else:
        if response.ok:
            result = response.json()
            render_risk_score(result["new_prediction"], result["old_prediction"])
            action = render_recommendation(result["new_prediction"])
            predictions.append(
                {
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "tenure": tenure,
                    "monthly_charges": monthly_charges,
                    "contract": contract,
                    "tech_support": has_tech_support,
                    "paperless_billing": paperless_billing,
                    "churn_probability": round(result["new_prediction"], 4),
                    "previous_model": round(result["old_prediction"], 4),
                    "risk_tier": risk_tier(
                        result["new_prediction"], low_cut / 100, high_cut / 100
                    ),
                    "recommendation": action,
                }
            )
        else:
            st.error(f"backend error {response.status_code}: {response.text}")

st.sidebar.subheader("Predictions")
if predictions:
    st.sidebar.caption(
        f"{len(predictions)} this session, last at {predictions[-1]['time'][-5:]}."
    )
    st.sidebar.download_button(
        "Download CSV",
        data=to_csv(predictions),
        file_name="churn_predictions.csv",
        mime="text/csv",
    )
else:
    st.sidebar.caption("None yet this session.")

card = json.loads(MODEL_CARD.read_text())
st.sidebar.subheader("Model")
st.sidebar.caption(
    f"{card['model']}, trained on {card['trained_on']} "
    f"with {card['training_rows']:,} customers."
)
