from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from stair_rag.corpus import document_card, get_document, list_playbooks
from stair_rag.eval import evaluate_gold
from stair_rag.paper import paper_payload
from stair_rag.paths import data_dir, demo_static_dir
from stair_rag.retrievers import compare_query
from stair_rag.toc import document_from_markdown, validate_document

STATIC = demo_static_dir()
MAX_MARKDOWN = 200_000

app = FastAPI(
    title="STAIR-RAG lab",
    version="0.1.0",
    description="Teaching demo for STAIR ToC retrieval. Paper: arXiv:2609.03874.",
)
app.mount("/static", StaticFiles(directory=STATIC), name="static")


class QueryBody(BaseModel):
    document_id: str = Field(..., min_length=1, max_length=64)
    query: str = Field(..., min_length=3, max_length=500)


class MarkdownBody(BaseModel):
    markdown: str = Field(..., min_length=1, max_length=MAX_MARKDOWN)
    title: str = Field(default="Uploaded document", max_length=200)
    query: str | None = Field(default=None, max_length=500)


@app.get("/")
def index() -> FileResponse:
    return FileResponse(
        STATIC / "index.html",
        headers={"Cache-Control": "no-store"},
    )


@app.get("/api/bootstrap")
def bootstrap() -> dict:
    docs = [document_card(doc) for doc in list_playbooks()]
    return {
        "paper": paper_payload(),
        "documents": docs,
        "methods": [
            {
                "id": "chunk_bm25",
                "label": "Chunk BM25",
                "role": "Classic RAG windows. Structure is discarded.",
            },
            {
                "id": "leaf_bm25",
                "label": "Leaf BM25",
                "role": "One document per leaf, no ToC path. Analog of DSI identifiers.",
            },
            {
                "id": "stair",
                "label": "STAIR-lite",
                "role": "ToC path in the index. Candidates are valid leaves only.",
            },
        ],
        "disclaimer": "SearchTome Recall@1 of 82.6% is Kumar et al. (2026), not this demo.",
    }


@app.post("/api/query")
def run_query(body: QueryBody) -> dict:
    try:
        doc = get_document(body.document_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Unknown document_id.") from exc
    comparison = compare_query(doc, body.query)
    return {
        "comparison": comparison.model_dump(),
        "tree": document_card(doc)["tree"],
        "disclaimer": "Local STAIR-lite, not the paper's finetuned Mistral STAIR.",
    }


@app.post("/api/toc/parse")
def parse_toc(body: MarkdownBody) -> dict:
    try:
        doc = document_from_markdown(body.markdown, title=body.title.strip() or "Uploaded document")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    report = validate_document(doc)
    payload: dict = {
        "document": document_card(doc),
        "report": report.model_dump(),
        "leaves": [
            {"id": n.id, "title": n.title, "chars": len(n.content)} for n in doc.leaves()
        ],
    }
    if body.query and report.ok:
        payload["comparison"] = compare_query(doc, body.query).model_dump()
    return payload


@app.get("/api/eval")
def eval_gold() -> dict:
    return evaluate_gold()


@app.get("/api/samples/{kind}")
def sample_markdown(kind: str) -> dict:
    allowed = {"valid": "valid-playbook.md", "broken": "broken-playbook.md"}
    filename = allowed.get(kind)
    if filename is None:
        raise HTTPException(status_code=404, detail="Unknown sample.")
    path = data_dir() / "samples" / filename
    return {
        "title": "Lost laptop playbook" if kind == "valid" else "Broken playbook",
        "markdown": path.read_text(encoding="utf-8"),
    }


def main() -> None:
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8765)
