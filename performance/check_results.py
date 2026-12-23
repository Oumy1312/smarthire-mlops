"""Transforme le fichier JTL de JMeter en décision de validation.

Le taux d'erreur doit rester inférieur ou égal à 1 % et le P95 inférieur
ou égal à 500 ms. Un dépassement arrête le pipeline avant le déploiement.
"""

import csv
import math
import os
from pathlib import Path

RESULTS = Path(os.environ.get("SMART_HIRE_JTL", "results.jtl"))
MAX_ERROR_RATE = float(os.environ.get("SMART_HIRE_MAX_ERROR_RATE", "0.01"))
MAX_P95_MS = int(os.environ.get("SMART_HIRE_MAX_P95_MS", "500"))


def main() -> None:
    with RESULTS.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    if not rows:
        raise ValueError("Aucun résultat JMeter")

    errors = sum(row["success"].lower() != "true" for row in rows)
    times = sorted(int(row["elapsed"]) for row in rows)
    error_rate = errors / len(rows)
    p95 = times[math.ceil(0.95 * len(times)) - 1]

    print("Requêtes :", len(rows))
    print("Taux d'erreur :", round(error_rate, 4))
    print("P95 :", p95, "ms")

    if error_rate > MAX_ERROR_RATE or p95 > MAX_P95_MS:
        raise ValueError("Validation des performances échouée")


if __name__ == "__main__":
    main()
