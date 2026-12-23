from app.nlp.anonymize import anonymize, contains_sensitive
from app.nlp.embed import HashEmbedder
from app.nlp.evaluate import gold_scores
from app.nlp.extract import extract_skills
from app.nlp.ingest import IngestError, choose_text, extract_pdf_text
from app.nlp.match import equivalent_points, match_requirements
from app.nlp.pipeline import analyze
from app.nlp.questions import question_is_allowed
from app.nlp.score import VERDICT_READY, VERDICT_REVISE, WEIGHTS
from app.nlp.textutil import detect_language, split_sections

CV = """Amina Benali, 29 ans, femme, nationalité française.
Compétences
Python, React et PostgreSQL. Travail d'équipe.
Expérience
5 ans de développement d'interfaces et d'API.
Formation
Master informatique.
"""


class SameFamily:
    """Deux formulations éloignées, un même vecteur : sert au statut équivalente."""

    def embed(self, texts: list[str]) -> list[list[float]]:
        vectors = []
        for text in texts:
            folded = text.casefold()
            if "kubernetes" in folded or "orchestration" in folded:
                vectors.append([1.0, 0.0])
            else:
                vectors.append([0.0, 1.0])
        return vectors


def test_cv_chiffre_au_repos_reste_lisible():
    from app.services.crypto import open_bytes, seal

    raw = b"%PDF-1.4 exemple"
    sealed = seal(raw)
    assert not sealed.startswith(b"%PDF")
    assert open_bytes(sealed) == raw
    assert open_bytes(raw) == raw


def test_anonymisation_retire_identite_age_et_nationalite():
    hidden = anonymize(CV, "Amina Benali")
    assert "Amina" not in hidden
    assert "Benali" not in hidden
    assert "29" not in hidden
    assert "femme" not in hidden.casefold()
    assert "française" not in hidden.casefold()
    assert "React" in hidden


def test_sections_et_langue():
    sections = split_sections(anonymize(CV, "Amina Benali"))
    assert "5 ans" in sections["experience"]
    assert "Master" in sections["education"]
    assert detect_language(CV) == "fr"


def test_alias_et_approximation():
    assert "JavaScript" in extract_skills("JS et Node.js")
    assert "JavaScript" not in extract_skills("Interface web Next.js")
    assert "Next.js" in extract_skills("Interface web Next.js")
    next_as_react = match_requirements([("React", "obligatoire")], "Interface web Next.js.", ["Next.js"], HashEmbedder())
    assert next_as_react[0].status == "equivalente"
    javascript_only = match_requirements([("React", "obligatoire")], "JavaScript et HTML.", ["JavaScript"], HashEmbedder())
    assert javascript_only[0].status == "equivalente"
    assert "Kubernetes" in extract_skills("Déploiement k8s")
    assert "PostgreSQL" in extract_skills("Postgressql au quotidien")


def test_jeu_annote_f1():
    scores = gold_scores()
    mean_f1 = sum(item[2] for item in scores) / len(scores)
    assert mean_f1 >= 0.8


def test_correlation_et_top10_humains():
    from app.nlp.evaluate import ranking_study

    correlation, overlap = ranking_study()
    assert correlation >= 0.7
    assert overlap >= 7


def test_statuts_presente_equivalente_non_detectee():
    present = match_requirements([("React", "obligatoire")], "React en production.", ["React"], HashEmbedder())
    assert present[0].status == "presente"
    assert present[0].points == 1

    related = match_requirements([("PostgreSQL", "souhaitee")], "Bases SQL au quotidien.", ["SQL"], HashEmbedder())
    assert related[0].status == "equivalente"

    equivalent = match_requirements(
        [("Kubernetes", "obligatoire")],
        "Mise en place d'une orchestration de conteneurs.",
        [],
        SameFamily(),
    )
    assert equivalent[0].status == "equivalente"
    assert 0.5 <= equivalent[0].points <= 0.8
    assert "orchestration" in equivalent[0].excerpt.casefold()

    missing = match_requirements([("Go", "souhaitee")], "Cuisine et service en salle.", [], HashEmbedder())
    assert missing[0].status == "non_detectee"
    assert missing[0].points == 0


def test_points_equivalents_suivent_la_similarite():
    assert equivalent_points(0.75) == 0.5
    assert equivalent_points(1) == 0.8


def test_verdict_et_poids():
    assert abs(sum(WEIGHTS.values()) - 1) < 1e-9
    ready = analyze(
        CV,
        requirements=[("React", "obligatoire"), ("PostgreSQL", "souhaitee")],
        experience_level="confirme",
        description="Concevoir des interfaces et des API pour une équipe produit.",
        full_name="Amina Benali",
        embedder=HashEmbedder(),
    )
    assert ready.card.verdict == VERDICT_READY
    assert ready.card.score > 0.6
    assert len(ready.questions) >= 4
    assert all("Amina" not in item.text for item in ready.questions)
    blocked = analyze(
        "Formation\nMaster lettres.\nExpérience\n2 ans d'accueil.",
        requirements=[("React", "obligatoire")],
        experience_level="confirme",
        description="Concevoir des interfaces React.",
        full_name="Amina Benali",
        embedder=HashEmbedder(),
    )
    assert blocked.card.verdict == VERDICT_REVISE
    assert any("non détectée" in advice.text for advice in blocked.recommendations)
    assert all("absente" not in advice.text for advice in blocked.recommendations)


def test_question_interdite():
    assert question_is_allowed("Décrivez une API que vous avez conçue.", "Amina Benali")
    assert not question_is_allowed("Quel est votre âge ?", "Amina Benali")
    assert not question_is_allowed("Que pense Amina de ce poste ?", "Amina Benali")


def test_ocr_de_secours_et_pdf():
    assert choose_text("trop court", "x" * 50).startswith("x")
    assert len(choose_text("y" * 50, "")) == 50
    try:
        choose_text("court", "court")
        raise AssertionError("un texte trop court doit être refusé")
    except IngestError:
        pass
    from fpdf import FPDF

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.multi_cell(0, 8, "Competences : Python, React et SQL.\nExperience : 5 ans de developpement.")
    assert "Python" in extract_pdf_text(bytes(pdf.output()))
