"""Prédiction du verdict pour les tests de charge et le monitoring.

Cette route ne lit aucun CV et ne consulte aucune candidature.
Elle applique le modèle entraîné sur les sous-scores déjà calculés.
"""

from fastapi import APIRouter, HTTPException
from prometheus_client import Counter
from pydantic import BaseModel, Field

from app.ml.labels import rule_label
from app.ml.model_io import get_model
from app.nlp.score import DECISION_WARNING, VERDICT_READY, VERDICT_REVISE

router = APIRouter()

PREDICTIONS = Counter(
    "smarthire_predictions_total",
    "Nombre de prédictions de verdict SmartHire",
    ["classe"],
)


class VerdictInput(BaseModel):
    technical: float = Field(ge=0, le=1)
    experience: float = Field(ge=0, le=1)
    education: float = Field(ge=0, le=1)
    soft: float = Field(ge=0, le=1)
    semantic: float = Field(ge=0, le=1)
    missing_required: int = Field(ge=0, le=20)


@router.post("/predict")
def predict(data: VerdictInput) -> dict[str, object]:
    try:
        model = get_model()
    except FileNotFoundError:
        raise HTTPException(status_code=503, detail="Modèle non entraîné") from None

    features = [
        [
            data.technical,
            data.experience,
            data.education,
            data.soft,
            data.semantic,
            data.missing_required,
        ]
    ]
    # Une estimation positive ne peut lever les prérequis de SmartHire.
    raw_prediction = int(model.predict(features)[0])
    prediction = min(raw_prediction, rule_label(*features[0]))
    PREDICTIONS.labels(classe=str(prediction)).inc()
    verdict = VERDICT_READY if prediction == 1 else VERDICT_REVISE
    return {
        "prediction": prediction,
        "model_prediction": raw_prediction,
        "verdict": verdict,
        "mention": DECISION_WARNING,
    }
