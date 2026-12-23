from unittest.mock import patch

import pytest
from app.database import Base, engine
from app.web import create_web_app
from fastapi.testclient import TestClient
from fpdf import FPDF
from sqlalchemy import inspect

INDEX = '<!doctype html><script src="/assets/app.js"></script>'
HTML = {"Accept": "text/html"}
PREDICT_INPUT = {
    "technical": 1,
    "experience": 1,
    "education": 1,
    "soft": 1,
    "semantic": 1,
    "missing_required": 0,
}


@pytest.fixture()
def web(tmp_path, monkeypatch):
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text(INDEX, encoding="utf-8")
    (dist / "assets" / "app.js").write_text("console.log('fixture');", encoding="utf-8")
    monkeypatch.setenv("DATA_DIR", str(tmp_path / "data"))
    Base.metadata.drop_all(bind=engine)
    with TestClient(create_web_app(dist)) as client:
        yield client


@pytest.mark.parametrize(
    "path", ["/", "/connexion", "/entreprise/postes/42", "/candidat/suivi"]
)
def test_spa_navigation(web, path):
    response = web.get(path, headers=HTML)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert response.text == INDEX
    assert web.head(path, headers=HTML).status_code == 200


def test_assets(web):
    response = web.get("/assets/app.js")
    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]
    assert response.text == "console.log('fixture');"
    assert web.get("/candidat/suivi").status_code == 404


@pytest.mark.parametrize(
    ("method", "path", "status"),
    [
        ("GET", "/api", 404),
        ("GET", "/api/unknown", 404),
        ("GET", "/jobs/unknown/missing", 404),
        ("GET", "/assets/missing", 404),
        ("GET", "/missing.css", 404),
        ("GET", "/api/auth/me", 401),
        ("GET", "/api/predict", 405),
        ("POST", "/api/predict", 422),
        ("POST", "/candidat", 404),
    ],
)
def test_spa_does_not_mask_errors(web, method, path, status):
    response = web.request(method, path, headers=HTML)
    assert response.status_code == status
    assert response.headers["content-type"].startswith("application/json")


def test_operational_routes(web):
    assert (
        web.get("/health").json() == web.get("/api/health").json() == {"status": "ok"}
    )
    assert web.get("/docs").status_code == 200
    assert "/predict" in web.get("/openapi.json").json()["paths"]
    assert "/api/predict" not in web.get("/openapi.json").json()["paths"]
    assert (
        web.get("/api/jobs/", follow_redirects=False)
        .headers["location"]
        .endswith("/api/jobs")
    )
    with patch("app.routers.predict.get_model") as get_model:
        get_model.return_value.predict.return_value = [1]
        assert web.post("/predict", json=PREDICT_INPUT).json()["prediction"] == 1
        assert web.post("/api/predict", json=PREDICT_INPUT).json()["prediction"] == 1
    metrics = web.get("/metrics")
    assert metrics.status_code == 200
    assert metrics.text.count("# HELP http_requests_total ") == 1
    assert 'handler="/api/predict"' in metrics.text


def test_api_alias_preserves_database_roles_and_cv_processing(web, tmp_path):
    assert inspect(engine).has_table("users")
    password = "Synthetic1!"
    tokens = {}
    for role in ("entreprise", "candidat"):
        response = web.post(
            "/api/auth/register",
            json={
                "full_name": "Compte synthétique",
                "email": f"{role}@example.com",
                "password": password,
                "role": role,
                "company_name": "Entreprise test" if role == "entreprise" else None,
            },
        )
        assert response.status_code == 201
        tokens[role] = {"Authorization": f"Bearer {response.json()['access_token']}"}

    job = {
        "title": "Développeur React",
        "description": "Développer des interfaces web pour un projet de test.",
        "experience_level": "confirme",
        "requirements": [{"label": "React", "kind": "obligatoire"}],
    }
    assert (
        web.post("/api/jobs", json=job, headers=tokens["candidat"]).status_code == 403
    )
    created = web.post("/api/jobs", json=job, headers=tokens["entreprise"])
    assert created.status_code == 201
    job_id = created.json()["id"]

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.multi_cell(0, 8, "Competences\nReact.\nExperience\n5 ans de developpement web.")
    submitted = web.post(
        f"/api/jobs/{job_id}/applications",
        headers=tokens["candidat"],
        data={"consent": "true"},
        files={"cv": ("synthetic.pdf", bytes(pdf.output()), "application/pdf")},
    )
    assert submitted.status_code == 201
    assert submitted.json()["transmitted"] is True
    assert list((tmp_path / "data" / "cv").rglob("*.pdf"))


def test_missing_build_keeps_api_available(tmp_path):
    client = TestClient(create_web_app(tmp_path / "missing"))
    assert client.get("/", headers=HTML).status_code == 503
    assert client.get("/api/health").status_code == 200
