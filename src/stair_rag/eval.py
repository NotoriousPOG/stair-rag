from __future__ import annotations

from collections import defaultdict

from stair_rag.corpus import load_playbooks
from stair_rag.retrievers import compare_query, gold_hit


def evaluate_gold() -> dict[str, object]:
    docs = load_playbooks()
    tallies: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    rows: list[dict[str, object]] = []
    for doc in docs.values():
        for gold in doc.gold_queries:
            comparison = compare_query(doc, gold.query)
            row: dict[str, object] = {
                "document_id": doc.id,
                "query": gold.query,
                "gold_leaf_id": gold.gold_leaf_id,
                "hits": {},
            }
            for result in comparison.results:
                ok = gold_hit(result, gold.gold_leaf_id, doc)
                tallies[result.method][1] += 1
                if ok:
                    tallies[result.method][0] += 1
                selected = result.selected
                row["hits"][result.method] = {  # type: ignore[index]
                    "ok": ok,
                    "unit_id": selected.unit_id if selected else None,
                    "title": selected.title if selected else None,
                    "score": selected.score if selected else None,
                }
            rows.append(row)

    methods = {}
    for method, (correct, total) in tallies.items():
        methods[method] = {
            "correct": correct,
            "total": total,
            "recall_at_1": round(correct / total, 4) if total else 0.0,
        }
    return {
        "disclaimer": "Local playbook gold set. Not SearchTome. Not the paper's 82.6% Recall@1.",
        "methods": methods,
        "rows": rows,
    }
