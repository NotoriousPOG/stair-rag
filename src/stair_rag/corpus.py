from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from stair_rag.models import Document
from stair_rag.paths import data_dir
from stair_rag.toc import document_from_markdown


@lru_cache(maxsize=1)
def load_playbooks() -> dict[str, Document]:
    docs: dict[str, Document] = {}
    for path in sorted((data_dir() / "playbooks").glob("*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        doc = Document.model_validate(raw)
        docs[doc.id] = doc
    return docs


def get_document(doc_id: str) -> Document:
    docs = load_playbooks()
    if doc_id not in docs:
        raise KeyError(doc_id)
    return docs[doc_id]


def load_source(name: str) -> Document:
    docs = load_playbooks()
    if name in docs:
        return docs[name]
    path = Path(name)
    if path.is_file():
        return document_from_markdown(
            path.read_text(encoding="utf-8"),
            doc_id=path.stem,
            title=path.stem,
        )
    known = ", ".join(sorted(docs))
    raise FileNotFoundError(f"Unknown document {name!r}. Bundled playbooks: {known}")



