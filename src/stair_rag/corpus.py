from __future__ import annotations

import json
from functools import lru_cache

from stair_rag.models import Document
from stair_rag.paths import data_dir
from stair_rag.toc import validate_document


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


def list_playbooks() -> list[Document]:
    docs = load_playbooks()
    preferred = ["ransomware", "phishing", "siem-triage"]
    ordered = [docs[key] for key in preferred if key in docs]
    ordered.extend(doc for key, doc in docs.items() if key not in preferred)
    return ordered


def tree_payload(doc: Document) -> list[dict[str, object]]:
    def conv(nid: str) -> dict[str, object]:
        node = doc.nodes[nid]
        return {
            "id": node.id,
            "title": node.title,
            "is_leaf": node.is_leaf,
            "level": node.level,
            "children": [conv(cid) for cid in node.children],
        }

    return [conv(rid) for rid in doc.root_ids]


def document_card(doc: Document) -> dict[str, object]:
    report = validate_document(doc)
    return {
        "id": doc.id,
        "title": doc.title,
        "domain": doc.domain,
        "source": doc.source,
        "summary": doc.summary,
        "leaf_count": report.leaf_count,
        "node_count": report.node_count,
        "gold_count": len(doc.gold_queries),
        "sample_queries": [q.query for q in doc.gold_queries[:4]],
        "tree": tree_payload(doc),
        "validation_ok": report.ok,
    }
