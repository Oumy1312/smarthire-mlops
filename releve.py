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
