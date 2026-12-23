"""Démonstration sans CV, à lancer depuis la racine avec python monitoring/demo.py."""

import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = json.loads((ROOT / ".github/azure.json").read_text(encoding="utf8"))["url"]


def main():
    with urllib.request.urlopen(URL + "/health", timeout=90) as response:
        if json.load(response)["status"] != "ok":
            raise RuntimeError("API indisponible")
    for i in range(12):
        n = i % 2
        body = dict(
            technical=1,
            experience=1,
            education=1,
            soft=1,
            semantic=1,
            missing_required=n,
        )
        request = urllib.request.Request(
            URL + "/predict",
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.load(response)
        print(f"Manquantes = {n} | {result['verdict']} | {result['mention']}")
        if result["prediction"] != 1 - n:
            raise ValueError("Verdict inattendu")
        time.sleep(3)
    with urllib.request.urlopen(URL + "/metrics", timeout=30) as response:
        for line in response.read().decode().splitlines():
            if line.startswith("smarthire_predictions_total"):
                print(line)


if __name__ == "__main__":
    main()
