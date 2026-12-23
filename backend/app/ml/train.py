"""Entraîne deux classifieurs et conserve celui qui a le meilleur F1 macro.

Les exemples sont une grille fixe des cinq sous-scores et du nombre de
compétences obligatoires non détectées. L'étiquette vient de la règle du
projet, pas d'un corpus public. Le fichier ``model.joblib`` est l'artefact
transmis au déploiement.
"""

import os
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")

import joblib
import mlflow
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split

from app.ml.labels import rule_label
from app.ml.model_io import MODEL_PATH

LEVELS = (0.0, 0.25, 0.5, 0.75, 1.0)
MISSING = (0, 1, 2)
F1_MINIMUM = float(os.getenv("SMART_HIRE_MIN_F1", "0.90"))


def dataset() -> tuple[list[list[float]], list[int]]:
    rows: list[list[float]] = []
    labels: list[int] = []
    for technical, experience, education, soft, semantic, missing in product(
        LEVELS, LEVELS, LEVELS, LEVELS, LEVELS, MISSING
    ):
        rows.append([technical, experience, education, soft, semantic, missing])
        labels.append(
            rule_label(technical, experience, education, soft, semantic, missing)
        )
    return rows, labels


def train() -> None:
    features, labels = dataset()
    x_train, x_val, y_train, y_val = train_test_split(
        features,
        labels,
        test_size=0.2,
        random_state=42,
        stratify=labels,
    )

    tracking = MODEL_PATH.parent / "mlflow.db"
    mlflow.set_tracking_uri(f"sqlite:///{tracking.as_posix()}")
    mlflow.set_experiment("SmartHire-MLOps")

    models = {
        "LogisticRegression": LogisticRegression(max_iter=1000),
        "RandomForest": RandomForestClassifier(n_estimators=100, random_state=42),
    }

    best_score = -1.0
    best_model = None
    best_name = None

    for name, model in models.items():
        with mlflow.start_run(run_name=name):
            model.fit(x_train, y_train)
            predictions = model.predict(x_val)
            accuracy = accuracy_score(y_val, predictions)
            f1 = f1_score(y_val, predictions, average="macro")

            mlflow.log_param("model_type", name)
            mlflow.log_params(model.get_params())
            mlflow.log_metric("accuracy", accuracy)
            mlflow.log_metric("f1_macro", f1)
            with TemporaryDirectory() as folder:
                artifact = Path(folder) / "model.joblib"
                joblib.dump(model, artifact)
                mlflow.log_artifact(str(artifact), artifact_path="model")

            print(f"{name}  accuracy={accuracy:.4f}  f1_macro={f1:.4f}")
            if f1 > best_score:
                best_score = f1
                best_model = model
                best_name = name

    print("Meilleur modèle :", best_name)
    print("F1-score :", round(best_score, 4))

    if best_score < F1_MINIMUM:
        raise ValueError("Validation du modèle échouée")

    joblib.dump(best_model, MODEL_PATH)
    print("Modèle enregistré :", MODEL_PATH)


if __name__ == "__main__":
    train()
