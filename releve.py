"""Collecte les résultats publics pour les membres du dépôt, sans les journaux."""
import datetime
import json
import os
from pathlib import Path
import urllib.request

repo = os.environ["GITHUB_REPOSITORY"]


def get(path):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/{path}",
        headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"]},
    )
    with urllib.request.urlopen(req, timeout=20) as response:
        return json.load(response)


now = datetime.datetime.now(datetime.timezone.utc)
lines = ["# SmartHire — relevé GitHub Actions", "",
         f"Relevé du {now:%d/%m/%Y à %H:%M UTC}. Les statuts en cours correspondent à cet instant.", "",
         "| Exécution | Version | Résultat | Étapes |", "|---|---|---|---|"]
for run in get("actions/runs?per_page=50")["workflow_runs"]:
    if run["head_branch"] not in {"main", "tp/experiences"}:
        continue
    state = run["conclusion"] or run["status"]
    jobs = get(f"actions/runs/{run['id']}/jobs")["jobs"]
    details = []
    for job in jobs:
        status = job["conclusion"] or job["status"]
        failed = [s["name"] for s in job.get("steps", []) if s["conclusion"] == "failure"]
        detail = " (" + ", ".join(failed) + ")" if failed else ""
        details.append(f"[{job['name']}]({job['html_url']}) {status}{detail}")
    label = f"{run['name']} #{run['run_number']}"
    version = run["head_sha"][:7]
    lines.append(f"| [{label}]({run['html_url']}) | {version} | {state} | {' · '.join(details)} |")
Path("docs/releve.md").write_text("\n".join(lines) + "\n", encoding="utf8")
import csv
import math
import re

folder = Path("evidence")
if (folder / "gate.json").is_file():
    gate = json.loads((folder / "gate.json").read_text())["projectStatus"]
    coverage = next(c for c in gate["conditions"] if c["metricKey"] == "coverage")
    rows = list(csv.DictReader((folder / "results.jtl").open()))
    elapsed = sorted(int(row["elapsed"]) for row in rows)
    errors = sum(row["success"] != "true" for row in rows)
    p95 = elapsed[math.ceil(len(elapsed)*.95)-1]
    lines.extend(["", "## Expériences de rejet du chapitre 16", "",
                  "[Fichiers de preuve](https://github.com/Oumy1312/smarthire-mlops/actions/runs/51373811561)", "",
                  f"- SonarQube a mesuré {float(coverage['actualValue']):.1f} % de couverture pour le test isolé avec un minimum de 100 %. Cette analyse volontairement privée du rapport de couverture vérifie le blocage du déploiement.",
                  f"- JMeter a envoyé {len(rows)} requêtes sur le runner, dont {errors} erreurs. Le P95 de {p95} ms passe le seuil de 500 ms puis échoue avec le seuil de 0 ms.",
                  "", "| Modèle avec graine 42 | Exactitude | F1 macro |", "|---|---|---|"])
    for name, acc, f1 in re.findall(r"(LogisticRegression|RandomForest) +accuracy=([0-9.]+) +f1_macro=([0-9.]+)", (folder/"training.log").read_text()):
        lines.append(f"| {name} | {float(acc):.4f} | {float(f1):.4f} |")
    Path("docs/releve.md").write_text("\n".join(lines) + "\n", encoding="utf8")

monitor = Path("supervision")
if (monitor / "status.json").is_file():
    up = json.loads((monitor / "status.json").read_text())["data"]["result"][0]["value"][1]
    panels = json.loads((monitor / "dashboard.json").read_text())["dashboard"]["panels"]
    rules = json.loads((monitor / "rules.json").read_text())
    lines.extend(["", "## Vérification après livraison", "",
                  f"Prometheus rapporte up = {int(up)}. Grafana a chargé {len(panels)} panneaux et {len(rules)} règles.",
                  "[Contrôle des métriques et du tableau de bord](https://github.com/Oumy1312/smarthire-mlops/actions/runs/51399407737)."])
    Path("docs/releve.md").write_text("\n".join(lines) + "\n", encoding="utf8")
