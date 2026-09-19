from __future__ import annotations

from stair_rag.bm25 import BM25, tokenize
from stair_rag.models import Document, Hit, MethodComparison, RetrievalResult, TocNode

CHUNK_WORDS = 70
CHUNK_OVERLAP = 12
TOP_K = 3

METHODS = {
    "chunk_bm25": "Chunk BM25",
    "leaf_bm25": "Leaf BM25 (DSI analog)",
    "stair": "STAIR-lite",
}


def _leaf_for_node(doc: Document, node: TocNode) -> bool:
    return node.is_leaf


def _hits_from_scores(
    *,
    method: str,
    query: str,
    doc: Document,
    unit_ids: list[str],
    titles: list[str],
    texts: list[str],
    kinds: list[str],
    leaf_flags: list[bool],
    paths: list[list[str]],
    scores: list[float],
    notes: list[str],
) -> RetrievalResult:
    ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
    hits: list[Hit] = []
    for i in ranked[:TOP_K]:
        if scores[i] <= 0 and hits:
            break
        hits.append(
            Hit(
                unit_id=unit_ids[i],
                title=titles[i],
                score=round(scores[i], 4),
                text=texts[i],
                is_leaf=leaf_flags[i],
                path=paths[i],
                kind=kinds[i],
                hallucinated=not leaf_flags[i] if method == "stair" else False,
            )
        )
    selected = hits[0] if hits else None
    if method == "stair" and selected and not selected.is_leaf:
        selected.hallucinated = True
        notes = notes + ["STAIR-lite rejected a non-leaf winner and failed closed."]
        selected = None
        hits = [h for h in hits if h.is_leaf][:TOP_K]
        selected = hits[0] if hits else None
    return RetrievalResult(
        method=method,
        label=METHODS[method],
        query=query,
        document_id=doc.id,
        hits=hits,
        selected=selected,
        notes=notes,
    )


def _reading_units(doc: Document) -> list[tuple[str, str, str]]:
    """Word stream tagged with the nearest enclosing leaf (or node)."""
    units: list[tuple[str, str, str]] = []
    current_leaf: str | None = None
    for node in doc.iter_preorder():
        if node.is_leaf:
            current_leaf = node.id
        heading = f"{node.id} {node.title}"
        owner = current_leaf or node.id
        units.append((owner, heading, node.title))
        if node.content.strip():
            units.append((owner, node.content.strip(), node.title))
    return units


def chunk_corpus(doc: Document) -> list[dict[str, object]]:
    words: list[tuple[str, str]] = []
    for owner, text, _title in _reading_units(doc):
        for token in tokenize(text):
            words.append((owner, token))
    if not words:
        return []
    chunks: list[dict[str, object]] = []
    i = 0
    n = 0
    step = max(CHUNK_WORDS - CHUNK_OVERLAP, 1)
    while i < len(words):
        window = words[i : i + CHUNK_WORDS]
        if not window:
            break
        n += 1
        owners: dict[str, int] = {}
        tokens: list[str] = []
        for owner, token in window:
            owners[owner] = owners.get(owner, 0) + 1
            tokens.append(token)
        owner = max(owners, key=owners.get)
        node = doc.nodes.get(owner)
        title = node.title if node else owner
        chunks.append(
            {
                "id": f"chunk-{n}",
                "owner": owner,
                "title": f"{owner} {title} (window {n})",
                "text": " ".join(tokens),
                "path": doc.path_titles(owner) if owner in doc.nodes else [owner],
                "is_leaf": bool(node and node.is_leaf),
            }
        )
        if i + CHUNK_WORDS >= len(words):
            break
        i += step
    return chunks


def retrieve(doc: Document, query: str, method: str, top_k: int = TOP_K) -> RetrievalResult:
    del top_k
    if method == "chunk_bm25":
        chunks = chunk_corpus(doc)
        if not chunks:
            return RetrievalResult(
                method=method,
                label=METHODS[method],
                query=query,
                document_id=doc.id,
                hits=[],
                selected=None,
                notes=["Document has no chunkable text."],
            )
        scores = BM25([str(c["text"]) for c in chunks]).scores(query)
        return _hits_from_scores(
            method=method,
            query=query,
            doc=doc,
            unit_ids=[str(c["id"]) for c in chunks],
            titles=[str(c["title"]) for c in chunks],
            texts=[str(c["text"]) for c in chunks],
            kinds=["chunk"] * len(chunks),
            leaf_flags=[bool(c["is_leaf"]) for c in chunks],
            paths=[list(c["path"]) for c in chunks],  # type: ignore[arg-type]
            scores=scores,
            notes=[
                "Length windows over reading order. Semantic ToC boundaries are not retrieval units."
            ],
        )

    leaves = doc.leaves()
    if not leaves:
        return RetrievalResult(
            method=method,
            label=METHODS.get(method, method),
            query=query,
            document_id=doc.id,
            hits=[],
            selected=None,
            notes=["Document has no ToC leaves."],
        )

    if method == "leaf_bm25":
        corpus = [leaf.content for leaf in leaves]
        notes = [
            "Each leaf is a document identifier, without the ToC path in the query side. Analog of DSI: the model (here BM25) must hit the leaf without seeing the outline."
        ]
    elif method == "stair":
        corpus = []
        for leaf in leaves:
            path = " / ".join(doc.path_titles(leaf.id))
            outline = f"{leaf.id} {path}"
            corpus.append(f"{outline} {outline} {outline} {leaf.title} {leaf.content}")
        notes = [
            "STAIR-lite: the ToC path is part of the indexed leaf, and the candidate set is only valid leaves (constrained generation analog). Not the paper's LoRA-finetuned Mistral."
        ]
    else:
        raise ValueError(f"Unknown method {method}")

    scores = BM25(corpus).scores(query)
    return _hits_from_scores(
        method=method,
        query=query,
        doc=doc,
        unit_ids=[leaf.id for leaf in leaves],
        titles=[f"{leaf.id} {leaf.title}" for leaf in leaves],
        texts=[leaf.content for leaf in leaves],
        kinds=["leaf"] * len(leaves),
        leaf_flags=[True] * len(leaves),
        paths=[doc.path_titles(leaf.id) for leaf in leaves],
        scores=scores,
        notes=notes,
    )


def compare_query(doc: Document, query: str) -> MethodComparison:
    order = ("chunk_bm25", "leaf_bm25", "stair")
    return MethodComparison(
        query=query,
        document_id=doc.id,
        results=[retrieve(doc, query, method) for method in order],
    )


def gold_hit(result: RetrievalResult, gold_leaf_id: str, doc: Document) -> bool:
    selected = result.selected
    if selected is None:
        return False
    if result.method == "chunk_bm25":
        # Chunk ids are chunk-N; owner leaf is encoded as the first token of the title.
        owner = selected.title.split(" ", 1)[0]
        return owner == gold_leaf_id
    return selected.unit_id == gold_leaf_id
