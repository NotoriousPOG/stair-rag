from stair_rag.corpus import get_document
from stair_rag.eval import evaluate_gold
from stair_rag.retrievers import compare_query, retrieve


def test_stair_returns_only_leaves() -> None:
    doc = get_document("ransomware")
    result = retrieve(doc, "When do we isolate an encrypted host?", "stair")
    assert result.selected is not None
    assert result.selected.is_leaf
    assert result.selected.unit_id == "3.1"
    assert not result.selected.hallucinated
    assert all(hit.is_leaf for hit in result.hits)


def test_chunk_method_does_not_use_leaf_ids() -> None:
    doc = get_document("ransomware")
    result = retrieve(doc, "When do we isolate an encrypted host?", "chunk_bm25")
    assert result.selected is not None
    assert result.selected.unit_id.startswith("chunk-")


def test_gold_set_stair_beats_or_ties_chunk() -> None:
    report = evaluate_gold()
    stair = report["methods"]["stair"]["recall_at_1"]
    chunk = report["methods"]["chunk_bm25"]["recall_at_1"]
    assert report["methods"]["stair"]["total"] >= 10
    assert stair >= chunk
    assert stair >= 0.7


def test_comparison_includes_three_methods() -> None:
    doc = get_document("phishing")
    comparison = compare_query(doc, "How do we pull a malicious inbox rule?")
    assert [r.method for r in comparison.results] == ["chunk_bm25", "leaf_bm25", "stair"]
    stair = comparison.results[2]
    assert stair.selected is not None
    assert stair.selected.unit_id == "3.1"
