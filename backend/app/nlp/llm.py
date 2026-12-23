"""Reformulation optionnelle. Sans URL, les textes de règles sont conservés."""

import json
import os
from urllib import request

from app.nlp.assistant import reply_keeps_facts
from app.nlp.questions import DraftQuestion, question_is_allowed


def reformulate(questions: list[DraftQuestion], full_name: str) -> list[DraftQuestion]:
    """Un LLM peut reformuler. Il ne peut pas ajouter une expérience absente du brouillon."""
    url = os.getenv("SMART_HIRE_LLM_URL", "").strip()
    if not url or not questions:
        return questions
    payload = json.dumps(
        {
            "instruction": (
                "Reformule chaque question en français, sans ajouter de fait, de date, "
                "d'employeur ou de compétence qui n'est pas déjà dans le texte."
            ),
            "questions": [item.text for item in questions],
        }
    ).encode("utf-8")
    call = request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    try:
        with request.urlopen(call, timeout=3) as response:
            body = json.loads(response.read().decode("utf-8"))
        rewritten = body.get("questions")
    except Exception:
        return questions
    if not isinstance(rewritten, list) or len(rewritten) != len(questions):
        return questions
    kept: list[DraftQuestion] = []
    for item, text in zip(questions, rewritten):
        if not isinstance(text, str) or not question_is_allowed(text, full_name):
            return questions
        kept.append(
            DraftQuestion(text=text.strip(), basis=item.basis, category=item.category, justification=item.justification)
        )
    return kept


def polish_reply(reply: str, *, allow_numbers: bool) -> str:
    """Reformule la réponse déjà rédigée. En cas d'échec, la réponse d'origine reste."""
    url = os.getenv("SMART_HIRE_LLM_URL", "").strip()
    if not url:
        return reply
    payload = json.dumps(
        {
            "instruction": (
                "Reformule la réponse en français, sans ajouter de fait, de nombre, "
                "de compétence ou de décision de recrutement."
            ),
            "reply": reply,
        }
    ).encode("utf-8")
    call = request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    try:
        with request.urlopen(call, timeout=3) as response:
            body = json.loads(response.read().decode("utf-8"))
        rewritten = body.get("reply")
    except Exception:
        return reply
    if not isinstance(rewritten, str) or not reply_keeps_facts(reply, rewritten.strip(), allow_numbers=allow_numbers):
        return reply
    return rewritten.strip()
