"""Lance les scénarios JMeter du TP sur POST /predict.

Depuis la racine du dépôt, avec Java 17 et le modèle déjà entraîné :

    python performance/run_scenarios.py --jmeter C:\\apache-jmeter\\bin\\jmeter.bat

Sans --toutes, le script s'arrête dès qu'un palier dépasse 1 % d'erreurs ou
500 ms de P95, et il exécute quand même le pic s'il n'a pas déjà saturé.
"""

import argparse
import csv
import math
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "performance" / "test.jmx"
OUT = ROOT / "performance" / "resultats"
HEALTH = "http://127.0.0.1:8000/health"

SCENARIOS = [
    ("reference", 10, 5, 10),
    ("validation", 20, 5, 10),
    ("charge", 50, 10, 20),
    ("stress-a", 100, 10, 20),
    ("stress-b", 200, 10, 20),
    ("stress-c", 500, 10, 20),
    ("stress-d", 1000, 10, 20),
    ("pic", 500, 1, 20),
]


def python_executable() -> Path:
    windows = ROOT / "backend" / ".venv" / "Scripts" / "python.exe"
    posix = ROOT / "backend" / ".venv" / "bin" / "python"
    if windows.is_file():
        return windows
    if posix.is_file():
        return posix
    return Path(sys.executable)


def wait_health(timeout: int = 40) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(HEALTH, timeout=2) as response:
                if response.status == 200:
                    return True
        except (urllib.error.URLError, TimeoutError):
            time.sleep(1)
    return False


def start_api(workers: int) -> subprocess.Popen:
    command = [
        str(python_executable()),
        "-m",
        "uvicorn",
        "app.main:app",
        "--host",
        "127.0.0.1",
        "--port",
        "8000",
    ]
    if workers > 1:
        command.extend(["--workers", str(workers)])
    return subprocess.Popen(command, cwd=ROOT / "backend")


def summarize(path: Path) -> dict[str, float]:
    with path.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError(f"Aucun échantillon dans {path}")
    times = sorted(int(row["elapsed"]) for row in rows)
    errors = sum(row["success"].lower() != "true" for row in rows)
    stamps = [int(row["timeStamp"]) for row in rows]
    span = max(stamps) - min(stamps)
    throughput = len(rows) / (span / 1000) if span else float(len(rows))
    p95 = times[math.ceil(0.95 * len(times)) - 1]
    return {
        "requetes": len(rows),
        "moyenne_ms": round(sum(times) / len(times), 1),
        "p95_ms": p95,
        "erreurs_pct": round(100 * errors / len(rows), 2),
        "debit": round(throughput, 1),
    }


def run_plan(
    jmeter: str, name: str, threads: int, ramp: int, loops: int, workers: int
) -> dict[str, float]:
    folder = OUT / f"w{workers}" / name
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    jtl = folder / "resultats.jtl"
    report = folder / "rapport"
    command = [
        jmeter,
        "-n",
        "-t",
        str(PLAN),
        "-l",
        str(jtl),
        "-e",
        "-o",
        str(report),
        f"-Jthreads={threads}",
        f"-Jramp={ramp}",
        f"-Jloops={loops}",
    ]
    print(
        f"Scénario {name} : {threads} utilisateurs, rampe {ramp}s, {loops} boucles",
        flush=True,
    )
    completed = subprocess.run(command, cwd=ROOT, check=False, stdin=subprocess.DEVNULL)
    if completed.returncode != 0 or not jtl.is_file():
        raise RuntimeError(f"JMeter a quitté avec le code {completed.returncode}")
    row = summarize(jtl)
    row.update({"scenario": name, "utilisateurs": threads, "workers": workers})
    print(
        f"  moyenne {row['moyenne_ms']} ms | P95 {row['p95_ms']} ms | "
        f"erreurs {row['erreurs_pct']} % | débit {row['debit']} req/s"
    )
    return row


def saturated(row: dict[str, float]) -> bool:
    return row["erreurs_pct"] > 1 or row["p95_ms"] > 500


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--jmeter", default=os.environ.get("JMETER", "jmeter"))
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--demarrer", action="store_true")
    parser.add_argument("--toutes", action="store_true")
    args = parser.parse_args()

    process = None
    if args.demarrer:
        process = start_api(args.workers)
    if not wait_health():
        if process is not None:
            process.terminate()
        raise SystemExit("L'API ne répond pas sur http://127.0.0.1:8000/health")

    rows: list[dict[str, float]] = []
    stop = False
    try:
        for name, threads, ramp, loops in SCENARIOS:
            if stop and name != "pic":
                continue
            if (
                name == "pic"
                and rows
                and (rows[-1]["erreurs_pct"] > 5 or rows[-1]["p95_ms"] > 2000)
            ):
                print("Pic non lancé : le palier précédent a déjà saturé la machine.")
                continue
            row = run_plan(args.jmeter, name, threads, ramp, loops, args.workers)
            rows.append(row)
            if (
                not args.toutes
                and name not in {"reference", "validation"}
                and saturated(row)
            ):
                print("Seuil dépassé : les paliers plus lourds ne sont pas lancés.")
                stop = True
    finally:
        if process is not None:
            process.terminate()
            process.wait(timeout=20)

    OUT.mkdir(parents=True, exist_ok=True)
    destination = OUT / f"synthese-w{args.workers}.csv"
    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "scenario",
                "workers",
                "utilisateurs",
                "requetes",
                "moyenne_ms",
                "p95_ms",
                "erreurs_pct",
                "debit",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)
    print("Synthèse :", destination)


if __name__ == "__main__":
    main()
