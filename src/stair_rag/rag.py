from __future__ import annotations

import re

from stair_rag.bm25 import tokenize
from stair_rag.models import Document, GroundedAnswer
from stair_rag.retrievers import retrieve
from stair_rag.toc import validate_document

SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def extractive_answer(query: str, text: str) -> str:
    """Grounded generation: the answer is sentences from the retrieved leaf only."""
    sentences = [part.strip() for part in SENTENCE_SPLIT.split((text or "").strip()) if part.strip()]
    if not sentences:
        return (text or "").strip()
    query_terms = set(tokenize(query))
    ranked: list[tuple[int, int, str]] = []
    for index, sentence in enumerate(sentences):
        overlap = len(query_terms & set(tokenize(sentence)))
        ranked.append((overlap, -index, sentence))
    ranked.sort(reverse=True)
    picked = [sentence for overlap, _index, sentence in ranked if overlap > 0][:2]
    if not picked:
        picked = sentences[:2]
    order = {sentence: index for index, sentence in enumerate(sentences)}
    picked.sort(key=lambda sentence: order[sentence])
    return " ".join(picked)


def answer_query(doc: Document, query: str) -> GroundedAnswer:
    report = validate_document(doc)
    errors = [issue.message for issue in report.issues if issue.severity == "error"]
    if errors:
        raise ValueError("ToC is not usable: " + "; ".join(errors))
    result = retrieve(doc, query, "stair")
    hit = result.selected
    if hit is None or not hit.is_leaf:
        raise ValueError("STAIR did not retrieve a legal leaf.")
    return GroundedAnswer(
        query=query,
        document_id=doc.id,
        leaf_id=hit.unit_id,
        title=hit.title,
        path=hit.path,
        evidence=hit.text,
        answer=extractive_answer(query, hit.text),
        score=hit.score,
        notes=result.notes,
    )
