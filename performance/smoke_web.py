"""Vérifie le paquet SmartHire sans créer de comptes ni écrire de données."""

import json
import re
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def smoke(origin: str) -> None:
    def request(path, *, status=200, media="application/json", payload=None):
        headers = {"Accept": media}
        data = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(payload).encode()
        try:
            response = urlopen(Request(origin + path, data, headers), timeout=30)
        except HTTPError as error:
            response = error
        with response:
            content_type = response.headers.get_content_type()
            if response.status != status or media not in content_type:
                raise RuntimeError(
                    f"{path}: HTTP {response.status}, {content_type}; "
                    f"attendu: HTTP {status}, {media}"
                )
            return response.read()

    home = request("/", media="text/html")
    bundle = re.search(rb'src="(/assets/[^"]+\.js)"', home)
    if bundle is None or b'id="root"' not in home:
        raise RuntimeError("Le build React n'est pas servi à la racine")
    request(bundle[1].decode(), media="javascript")
    if request("/entreprise/postes/42", media="text/html") != home:
        raise RuntimeError("L'accès direct à une route SPA ne renvoie pas l'index")

    for path in ("/health", "/api/health"):
        if json.loads(request(path)) != {"status": "ok"}:
            raise RuntimeError(f"{path}: état inattendu")
    request("/api/auth/criteria")
    request("/api/auth/me", status=401)
    request("/api/route-inexistante", status=404)
    request("/docs", media="text/html")

    for missing in (0, 1):
        payload = dict.fromkeys(
            ("technical", "experience", "education", "soft", "semantic"), 1
        )
        payload["missing_required"] = missing
        for path in ("/predict", "/api/predict"):
            result = json.loads(request(path, payload=payload))
            if result.get("prediction") != 1 - missing:
                raise RuntimeError(
                    f"{path}: prédiction inattendue pour missing={missing}"
                )

    metrics = request("/metrics", media="text/plain")
    if not re.search(rb"^smarthire_predictions_total\{", metrics, re.MULTILINE):
        raise RuntimeError("La métrique des prédictions est absente")


if __name__ == "__main__":
    smoke(sys.argv[1].rstrip("/"))
    print("Smoke tests SmartHire réussis.")
