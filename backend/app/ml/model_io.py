"""Lecture du modèle sélectionné par l'entraînement."""

from functools import lru_cache
from pathlib import Path

import joblib

MODEL_PATH = Path(__file__).resolve().parents[2] / "model.joblib"


@lru_cache
def get_model():
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(MODEL_PATH)
    return joblib.load(MODEL_PATH)
