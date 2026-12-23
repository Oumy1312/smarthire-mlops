from unittest.mock import patch

from app.ml.labels import rule_label
from app.nlp.score import DECISION_WARNING, VERDICT_READY, VERDICT_REVISE

PROFIL = {
    "technical": 0.82,
    "experience": 0.70,
    "education": 0.80,
    "soft": 0.60,
    "semantic": 0.55,
    "missing_required": 0,
}


def test_health_reste_disponible(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_accueil(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "SmartHire API"


def test_regle_du_verdict():
    assert rule_label(1, 1, 1, 1, 1, 0) == 1
    assert rule_label(1, 1, 1, 1, 1, 1) == 0
    assert rule_label(0.5, 0.5, 0.5, 0.5, 0.5, 0) == 0
    assert rule_label(1, 1, 0, 0, 0, 0) == 1
    assert rule_label(1, 0, 0, 0, 0, 0) == 0


def test_prediction_adaptee(client):
    with patch("app.routers.predict.get_model") as model:
        model.return_value.predict.return_value = [1]
        response = client.post("/predict", json=PROFIL)

    assert response.status_code == 200
    body = response.json()
    assert body["prediction"] == 1
    assert body["verdict"] == VERDICT_READY
    assert body["mention"] == DECISION_WARNING


def test_prediction_a_modifier(client):
    with patch("app.routers.predict.get_model") as model:
        model.return_value.predict.return_value = [0]
        response = client.post("/predict", json={**PROFIL, "missing_required": 2})

    assert response.status_code == 200
    body = response.json()
    assert body["prediction"] == 0
    assert body["verdict"] == VERDICT_REVISE


def test_prerequis_prioritaires_sur_le_modele(client):
    scores = {key: 1 for key in PROFIL}
    with patch("app.routers.predict.get_model") as model:
        model.return_value.predict.return_value = [1]
        for profil in (scores, {key: 0 for key in PROFIL}):
            response = client.post("/predict", json=profil)
            assert response.status_code == 200
            body = response.json()
            assert body["model_prediction"] == 1
            assert body["prediction"] == 0
            assert body["verdict"] == VERDICT_REVISE


def test_prediction_sans_modele(client):
    with patch(
        "app.routers.predict.get_model",
        side_effect=FileNotFoundError("model.joblib"),
    ):
        response = client.post("/predict", json=PROFIL)
    assert response.status_code == 503


def test_donnees_invalides(client):
    response = client.post("/predict", json={})
    assert response.status_code == 422


def test_metrics(client):
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "smarthire_predictions_total" in response.text
