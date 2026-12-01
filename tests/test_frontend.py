import json
from pathlib import Path
from unittest.mock import Mock

import pytest
import requests
from streamlit.testing.v1 import AppTest

from frontend_lib.frontend_payload import CONTRACTS
from frontend_lib.frontend_reference import load_reference

ROOT = Path(__file__).parents[1]
APP = str(ROOT / "frontend.py")
MODEL_CARD = ROOT / "models" / "model_card.json"


@pytest.fixture
def post(monkeypatch):
    """Replace requests.post so the page never reaches a real backend."""
    mock = Mock()
    monkeypatch.setattr(requests, "post", mock)
    return mock


@pytest.fixture(autouse=True)
def health(monkeypatch):
    """Replace requests.get so the health check reports a running backend."""
    mock = Mock(return_value=Mock(ok=True))
    monkeypatch.setattr(requests, "get", mock)
    return mock


def run_app():
    """Load and run the page once, failing on any uncaught exception."""
    app = AppTest.from_file(APP).run()
    assert not app.exception
    return app


def test_page_renders_all_inputs():
    """The form exposes every model feature plus the remaining contract."""
    app = run_app()

    assert len(app.main.number_input) == 3
    assert len(app.toggle) == 2
    assert len(app.selectbox) == 1


def test_predict_shows_probability_from_backend(post):
    """A successful response is shown as a percentage with its risk tier."""
    post.return_value = Mock(
        ok=True, json=lambda: {"new_prediction": 0.4236, "old_prediction": 0.3812}
    )
    app = run_app()

    app.button[0].click().run()

    assert post.call_args.args[0].endswith("/predict_both")
    assert app.metric[0].value == "42.4%"
    captions = [c.value for c in app.main.caption]
    assert "Moderate Risk" in captions
    assert any("38.1%" in c for c in captions)


def test_predict_sends_selected_contract(post):
    """The chosen contract reaches the request body as its one-hot dummy."""
    post.return_value = Mock(
        ok=True, json=lambda: {"new_prediction": 0.1, "old_prediction": 0.1}
    )
    app = run_app()

    app.selectbox[0].select(CONTRACTS[2]).run()
    app.button[0].click().run()

    body = post.call_args.kwargs["json"]
    assert (body["1year_contract"], body["2year_contract"]) == (0, 1)


def test_backend_error_is_reported(post):
    """A failed response is surfaced to the user instead of crashing."""
    post.return_value = Mock(ok=False, status_code=422, text="bad input")
    app = run_app()

    app.button[0].click().run()

    assert "422" in app.error[0].value


def test_toggle_note_follows_state():
    """The description under a yes or no line changes when it is toggled."""
    app = run_app()
    before = [m.value for m in app.markdown]

    app.toggle[1].set_value(True).run()

    assert [m.value for m in app.markdown] != before


def test_badge_shows_backend_status(health):
    """The badge says online when /health answers and starting when it fails."""
    assert "Model online" in run_app().markdown[0].value

    health.side_effect = requests.ConnectionError
    assert "Model starting" in run_app().markdown[0].value


def test_unreachable_backend_shows_friendly_warning(post):
    """A cold or missing backend gives a retry hint instead of a traceback."""
    post.side_effect = requests.ConnectionError
    app = run_app()

    app.button[0].click().run()

    assert not app.exception
    assert "still starting" in app.warning[0].value


def test_inputs_are_placed_against_history():
    """A caption ranks the numeric inputs against historic customers."""
    app = run_app()

    rows = load_reference()["rows"]
    assert any(
        f"Compared with {rows:,} historic customers" in c.value for c in app.caption
    )
    assert not app.warning


def test_unusual_tenure_triggers_warning():
    """A value outside the historic middle 98% is flagged before predicting."""
    app = run_app()

    app.number_input[0].set_value(110).run()

    assert "Tenure of 110 months is unusual" in app.warning[0].value


def test_distribution_bubbles_mark_entered_values():
    """Each bubble holds a histogram with a line at the value typed above."""
    app = run_app()

    app.number_input[0].set_value(30).run()
    app.number_input[1].set_value(55.5).run()

    labels = [p.proto.popover.label for p in app.get("popover")]
    assert labels == ["Tenure distribution", "Payment distribution"]
    marked = [
        json.loads(c.proto.spec)["layer"][1]["data"]["values"][0]["value"]
        for c in app.get("vega_lite_chart")
    ]
    assert marked == [30, 55.5]


def test_sidebar_thresholds_change_the_tier(post):
    """Moving the cuts in the sidebar reclassifies the same prediction."""
    post.return_value = Mock(
        ok=True, json=lambda: {"new_prediction": 0.45, "old_prediction": 0.5}
    )
    app = run_app()

    app.sidebar.slider[0].set_value((50, 80)).run()
    app.button[0].click().run()

    assert "Low Risk" in [c.value for c in app.main.caption]


def test_prediction_is_recorded_for_download(post):
    """After a prediction the sidebar counts it and offers a CSV download."""
    post.return_value = Mock(
        ok=True, json=lambda: {"new_prediction": 0.2, "old_prediction": 0.3}
    )
    app = run_app()
    assert "None yet" in app.sidebar.caption[0].value

    app.button[0].click().run()

    assert len(app.session_state["predictions"]) == 1
    assert app.sidebar.caption[0].value.startswith("1 this session")


def test_sidebar_shows_model_card():
    """The sidebar states when the model was trained and on how much data."""
    model = run_app().sidebar.caption[-1].value

    card = json.loads(MODEL_CARD.read_text())

    assert f"trained on {card['trained_on']}" in model
    assert f"{card['training_rows']:,} customers" in model


@pytest.mark.parametrize(
    ("probability", "remaining", "action"),
    [
        (0.02, None, "Not worth contacting"),
        (0.5, None, "Contact now"),
        (0.5, 1, "Contact now"),
    ],
)
def test_recommendation_after_predicting(post, probability, remaining, action):
    """With the default costs, a $70 Month-to-Month customer is worth contacting
    above 3%, and with no remaining months given the full one-month term is used."""
    post.return_value = Mock(
        ok=True, json=lambda: {"new_prediction": probability, "old_prediction": 0.3}
    )
    app = run_app()

    app.main.number_input[2].set_value(remaining).run()
    app.button[0].click().run()

    assert app.main.markdown[-1].value == f"**{action}**"
    assert "Worth contacting above 3%" in app.main.caption[-1].value


def test_remaining_contract_sets_contact_timing(post):
    """A Two Year customer with 10 months left is contacted in 8 months."""
    post.return_value = Mock(
        ok=True, json=lambda: {"new_prediction": 0.5, "old_prediction": 0.3}
    )
    app = run_app()

    app.selectbox[0].set_value(CONTRACTS[2]).run()
    app.main.number_input[2].set_value(10).run()
    app.button[0].click().run()

    assert app.main.markdown[-1].value == "**Contact in 8 months**"


def test_outreach_settings_move_the_threshold(post):
    """Raising the outreach cost to $400 makes a 50% risk not worth contacting."""
    post.return_value = Mock(
        ok=True, json=lambda: {"new_prediction": 0.5, "old_prediction": 0.3}
    )
    app = run_app()

    app.sidebar.number_input[0].set_value(400.0).run()
    app.button[0].click().run()

    assert app.main.markdown[-1].value == "**Not worth contacting**"


def test_unreachable_threshold_is_not_shown_above_100_percent(post):
    """When outreach costs more than any churn risk can justify, no threshold
    above 100% is shown."""
    post.return_value = Mock(
        ok=True, json=lambda: {"new_prediction": 0.9, "old_prediction": 0.3}
    )
    app = run_app()

    app.sidebar.number_input[0].set_value(1000.0).run()
    app.button[0].click().run()

    assert "even at 100% churn" in app.main.caption[-1].value
