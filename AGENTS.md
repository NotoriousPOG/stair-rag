# Project instructions

## Purpose and architecture

STAIR-RAG is a teaching repository for STAIR (STructure Aware Information Retriever), a table-of-contents retrieval method from Kumar et al., arXiv:2609.03874 (2026). The live demo does not fine-tune Mistral. It implements the method's retrieval unit (ToC leaves), constrained leaf selection, and a cybersecurity playbook lab.

Components:

- `src/stair_rag/`: ToC model, BM25, chunk/leaf/STAIR retrievers, markdown ToC parser, validator, SearchTome citation data, FastAPI demo server.
- `data/playbooks/`: authored incident-response playbooks with gold queries.
- `data/paper/`: cited SearchTome metrics and qualitative examples from the paper.
- `data/samples/`: markdown fixtures for ToC create/validate.
- `demo/static/`: Carbon-inspired lab UI.
- `tests/`: engine, validator, gold-set, and API checks.

No GPU, no paid API, and no secrets are required.

## Working boundaries

- Preserve unrelated changes.
- Keep secrets, sessions, private data, and environment files out of version control.
- Do not claim SearchTome Recall@1 of 82.6% as a result of this demo. That figure is Kumar et al. (2026) on SearchTome.
- Do not label the local leaf retriever as the paper's LoRA-finetuned Mistral STAIR.
- Require approval for destructive operations, deployments, or GitHub push/publish.

## Versions

Verified 2026-09-19 from PyPI:

- Python >= 3.11 (developed on 3.14.7)
- fastapi==0.141.1
- uvicorn==0.53.0
- pydantic==2.13.5
- pytest==9.1.1
- httpx==0.28.1

Do not add embedding models, Elasticsearch, or LLM clients unless a later phase explicitly requires them.

## Commands and validation

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest -q
.venv/bin/stair demo --host 127.0.0.1 --port 8765
```

CLI:

```bash
.venv/bin/stair query ransomware "When do we isolate an encrypted host?"
.venv/bin/stair eval
.venv/bin/stair validate data/samples/broken-playbook.md
```

Visual check: open `http://127.0.0.1:8765`, run a lab query, compare methods, validate a sample ToC, and confirm Method/Workflow/Paper copy cites arXiv:2609.03874.

## Documentation routing

- Read `SPEC.md` for requirements and acceptance criteria.
- Read `ROADMAP.md` for phase order, risks, and exit criteria.
- Read `TASKS.md` for current work and validation status.
- Read `DESIGN.md` before any visual change.
