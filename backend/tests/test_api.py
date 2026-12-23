from app.credentials import PASSWORD_UPPER

VALID_PASSWORD = "Analyse1!"
JOB = {
    "title": "Développeur fullstack",
    "description": "Concevoir des interfaces et des API pour une équipe produit.",
    "experience_level": "confirme",
    "requirements": [
        {"label": "React", "kind": "obligatoire"},
        {"label": "PostgreSQL", "kind": "souhaitee"},
    ],
}


def register(client, email, role="candidat", company_name=None):
    payload = {
        "full_name": "Amina Benali",
        "email": email,
        "password": VALID_PASSWORD,
        "role": role,
        "company_name": company_name,
    }
    return client.post("/auth/register", json=payload)


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_inscription_refuse_un_mot_de_passe_sans_majuscule(client):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Amina Benali",
            "email": "amina@example.com",
            "password": "analyse1!",
            "role": "candidat",
        },
    )
    assert response.status_code == 422
    assert PASSWORD_UPPER in response.json()["detail"]["criteria"]


def test_inscription_entreprise_et_connexion(client):
    created = register(client, "studio@example.com", role="entreprise", company_name="Studio Nord")
    assert created.status_code == 201
    body = created.json()
    assert body["user"]["role"] == "entreprise"
    assert body["user"]["company_name"] == "Studio Nord"

    logged = client.post("/auth/login", json={"email": "Studio@Example.com", "password": VALID_PASSWORD})
    assert logged.status_code == 200
    assert logged.json()["user"]["email"] == "studio@example.com"


def test_email_deja_utilise(client):
    assert register(client, "amina@example.com").status_code == 201
    again = register(client, "amina@example.com")
    assert again.status_code == 409


def test_connexion_incorrecte(client):
    register(client, "amina@example.com")
    response = client.post("/auth/login", json={"email": "amina@example.com", "password": "AutreMot1!"})
    assert response.status_code == 401


def test_candidat_voit_les_postes_ouverts_et_pas_ceux_des_autres(client):
    company = register(client, "studio@example.com", role="entreprise", company_name="Studio Nord")
    other = register(client, "autre@example.com", role="entreprise", company_name="Atelier Sud")
    candidate = register(client, "amina@example.com")
    company_token = company.json()["access_token"]
    other_token = other.json()["access_token"]
    candidate_token = candidate.json()["access_token"]

    forbidden = client.post("/jobs", json=JOB, headers=auth(candidate_token))
    assert forbidden.status_code == 403

    created = client.post("/jobs", json=JOB, headers=auth(company_token))
    assert created.status_code == 201
    job_id = created.json()["id"]
    assert created.json()["requirements"][0]["label"] == "React"

    hidden = client.put(
        f"/jobs/{job_id}",
        json={**JOB, "status": "cloture"},
        headers=auth(other_token),
    )
    assert hidden.status_code == 404

    visible = client.get("/jobs", headers=auth(candidate_token))
    assert visible.status_code == 200
    assert [job["title"] for job in visible.json()] == ["Développeur fullstack"]

    closed = client.put(
        f"/jobs/{job_id}",
        json={
            **JOB,
            "title": "Développeur backend",
            "requirements": [{"label": "Python", "kind": "obligatoire"}],
            "status": "cloture",
        },
        headers=auth(company_token),
    )
    assert closed.status_code == 200
    assert closed.json()["title"] == "Développeur backend"
    assert closed.json()["status"] == "cloture"

    after = client.get("/jobs", headers=auth(candidate_token))
    assert after.json() == []

    mine = client.get("/me/jobs", headers=auth(company_token))
    assert mine.status_code == 200
    assert mine.json()[0]["status"] == "cloture"
    assert mine.json()[0]["requirements"][0]["label"] == "Python"


def test_poste_sans_competence_obligatoire(client):
    company = register(client, "studio@example.com", role="entreprise", company_name="Studio Nord")
    response = client.post(
        "/jobs",
        json={**JOB, "requirements": [{"label": "Docker", "kind": "souhaitee"}]},
        headers=auth(company.json()["access_token"]),
    )
    assert response.status_code == 422
    assert "obligatoire" in response.json()["detail"]["message"]


def test_une_virgule_separe_les_competences(client):
    company = register(client, "studio-split@example.com", role="entreprise", company_name="Studio Nord")
    token = company.json()["access_token"]
    created = client.post(
        "/jobs",
        json={
            **JOB,
            "requirements": [
                {"label": "Python, FastAPI, PostgreSQL", "kind": "obligatoire"},
                {"label": "Docker, Git", "kind": "souhaitee"},
            ],
        },
        headers=auth(token),
    )
    assert created.status_code == 201
    labels = [(item["label"], item["kind"]) for item in created.json()["requirements"]]
    assert labels == [
        ("Python", "obligatoire"),
        ("FastAPI", "obligatoire"),
        ("PostgreSQL", "obligatoire"),
        ("Docker", "souhaitee"),
        ("Git", "souhaitee"),
    ]
    weights = client.get("/auth/me/weights", headers=auth(token))
    assert weights.status_code == 200
    assert weights.json()["technical"] == 0.45
