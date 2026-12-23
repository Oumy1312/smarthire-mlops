"""Export PDF du classement, réservé à l'entreprise du poste."""

from fpdf import FPDF

from app.nlp.score import DECISION_WARNING, WEIGHTS


def ranking_pdf(title: str, rows: list[tuple[str, float, str]], weights: dict[str, float] | None = None) -> bytes:
    document = FPDF()
    document.set_compression(False)
    document.add_page()
    _write(document, f"Classement - {title}", size=14, height=8)
    document.ln(2)
    _write(document, DECISION_WARNING, size=11, height=7)
    document.ln(2)
    table = weights or WEIGHTS
    shown = ", ".join(f"{name} {int(round(value * 100))} %" for name, value in table.items())
    _write(document, f"Poids : {shown}", size=11, height=6)
    document.ln(4)
    if not rows:
        _write(document, "Aucune candidature.", size=11, height=6)
        return bytes(document.output())
    for index, (name, score, verdict) in enumerate(rows, start=1):
        line = f"{index}. {name} - {round(score * 100, 1)} / 100 - {verdict}"
        _write(document, line, size=11, height=6)
    return bytes(document.output())


def sheet_pdf(
    *,
    name: str,
    email: str,
    score: float,
    verdict: str,
    subscores: dict[str, float | None],
    matches: list[tuple[str, str, str]],
    questions: list[str],
) -> bytes:
    """Fiche d'un candidat, réservée à l'entreprise du poste."""
    document = FPDF()
    document.set_compression(False)
    document.add_page()
    _write(document, f"Fiche - {name}", size=14, height=8)
    document.ln(2)
    _write(document, DECISION_WARNING, size=11, height=7)
    document.ln(2)
    _write(document, email, size=11, height=6)
    _write(document, f"Score : {round(score * 100, 1)} / 100", size=11, height=6)
    _write(document, verdict, size=11, height=6)
    document.ln(2)
    _write(document, "Sous-scores", size=12, height=7)
    for key, value in subscores.items():
        shown = "non compte" if value is None else f"{round(value * 100, 1)} / 100"
        _write(document, f"{key} : {shown}", size=11, height=6)
    document.ln(2)
    _write(document, "Competences", size=12, height=7)
    if not matches:
        _write(document, "Aucune competence enregistree.", size=11, height=6)
    for label, status, excerpt in matches:
        _write(document, f"{label} - {status}", size=11, height=6)
        if excerpt:
            _write(document, excerpt, size=10, height=5)
    document.ln(2)
    _write(document, "Questions d'entretien", size=12, height=7)
    if not questions:
        _write(document, "Aucune question.", size=11, height=6)
    for index, question in enumerate(questions, start=1):
        _write(document, f"{index}. {question}", size=11, height=6)
    return bytes(document.output())


def _write(document: FPDF, text: str, *, size: int, height: int) -> None:
    """Revient à la marge gauche. Sans cela, la deuxième ligne sort de la page."""
    document.set_font("Helvetica", size=size)
    document.multi_cell(0, height, _latin(text), new_x="LMARGIN", new_y="NEXT")


def _latin(value: str) -> str:
    return value.encode("latin-1", "replace").decode("latin-1")
