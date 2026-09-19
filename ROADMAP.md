# Project roadmap

## Phase 1: README diagram and STAIR RAG CLI

Status: Complete

### Outcome

A repo that cites STAIR, shows chunk RAG vs ToC retrieval in `docs/stair-overview.svg`, and answers playbook questions by retrieving a legal leaf then generating from that leaf only.

### Included work

- Citation data and playbook corpus.
- Constrained leaf retriever and extractive generator.
- Markdown ToC parse/validate.
- CLI: `answer`, `compare`, `eval`, `validate`.
- README diagram with Kumar et al. 2026 (not Zhou et al. 2023).

### Dependencies and risks

- STAIR-lite is BM25-on-leaves, not the paper LoRA. Named as such.
- 82.6% is the paper's SearchTome number.

### Exit criteria

- pytest green.
- `stair answer` returns a cited leaf.
- README visual matches the method and the correct paper.

### Validation and rollback

- Automated: `pytest -q`, `stair eval`, `stair answer ransomware "When do we isolate an encrypted host?"`.
- Manual: read README diagram labels.
- Rollback: new repo; delete if abandoned.

## Phase 2: ToC factory for uploaded documents

Status: Planned

See `docs/toc-validation-roadmap.svg`. Pipeline: parse headings, generate a candidate ToC, check coverage, check hierarchy, check heading-to-text alignment, approve or fall back.

### Outcome

Users upload markdown or PDF, get a candidate ToC, repair it, then index leaves.

### Included work

- PDF outline extraction with PyMuPDF (optional extra; AGPL).
- Heading fallback when there is no outline.
- Validation gates that block answering on error-level issues.

### Exit criteria

- A PDF with an outline yields leaves that cover the body.
- A PDF without an outline is rejected or sent to the planned inducer, never silently chunked as STAIR.

## Phase 3: Induced ToCs and optional parametric STAIR

Status: Planned

### Outcome

Unstructured playbooks get a proposed ToC (paper future work). Optional constrained generation with a real LLM.

### Exit criteria

- Induced ToC + validator + human accept produces a document `stair answer` can use.
- Illegal leaf ids still fail closed.
