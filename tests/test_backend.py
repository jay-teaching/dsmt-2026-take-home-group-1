import pytest
from fastapi.testclient import TestClient

import backend

client = TestClient(backend.app)


def test_health_is_ok_when_models_predict():
    """A working backend answers 200 with a test prediction from each model."""
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_health_is_unavailable_when_a_model_fails(monkeypatch: pytest.MonkeyPatch):
    """A failing model answers 503, so a status-code check sees it as down."""

    def broken(**_: float) -> float:
        raise ValueError("model file is corrupt")

    monkeypatch.setattr(backend, "new_make_prediction", broken)

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {
        "status": "unhealthy",
        "api": "running",
        "model": "error",
        "error": "model file is corrupt",
    }
