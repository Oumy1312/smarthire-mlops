"""Lit un PDF. Si le texte est trop court, tente un OCR de secours."""

import io

from app.nlp.textutil import clean_extracted

MIN_CHARS = 40


class IngestError(Exception):
    pass


def extract_pdf_text(payload: bytes) -> str:
    if not payload.startswith(b"%PDF"):
        raise IngestError("Le fichier doit être un PDF.")
    native = _pdfplumber_text(payload)
    if len(native) >= MIN_CHARS:
        return native
    ocr_text = _ocr_text(payload)
    return choose_text(native, ocr_text)


def choose_text(native: str, ocr_text: str) -> str:
    if len(native.strip()) >= MIN_CHARS:
        return clean_extracted(native)
    if len(ocr_text.strip()) >= MIN_CHARS:
        return clean_extracted(ocr_text)
    raise IngestError(
        "Le PDF ne contient pas assez de texte. L'OCR de secours est indisponible ou n'a rien lu."
    )


def _pdfplumber_text(payload: bytes) -> str:
    import pdfplumber

    try:
        with pdfplumber.open(io.BytesIO(payload)) as document:
            parts = [(page.extract_text() or "") for page in document.pages]
    except Exception as error:
        raise IngestError("Ce PDF n'a pas pu être lu.") from error
    return clean_extracted("\n".join(parts))


def _ocr_text(payload: bytes) -> str:
    """pytesseract n'est utilisé que si le binaire Tesseract est installé."""
    try:
        import pdfplumber
        import pytesseract
    except ImportError:
        return ""
    chunks: list[str] = []
    try:
        with pdfplumber.open(io.BytesIO(payload)) as document:
            for page in document.pages[:5]:
                image = page.to_image(resolution=150).original
                chunks.append(pytesseract.image_to_string(image, lang="fra+eng"))
    except Exception:
        return ""
    return clean_extracted("\n".join(chunks))
