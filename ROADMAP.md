# Project roadmap

## Phase 1: Teaching engine and playbook lab

Status: Complete

### Outcome

A local repo that cites STAIR, explains ToC retrieval, compares it with chunk RAG, and runs constrained leaf retrieval on cybersecurity playbooks. Users can create and validate ToCs from markdown.

### Included work

- Planning docs, DESIGN.md, citation data.
- ToC model, BM25, chunk/leaf/STAIR-lite retrievers, gold eval.
- Three playbooks with gold queries.
- Markdown ToC extract + validate.
- FastAPI demo: Method, Lab, Workflow, ToC workshop, Paper.
- Tests.

### Dependencies and risks

- Risk: visitors may think the demo reproduced SearchTome. Mitigation: explicit "paper result vs this demo" labeling on every results surface.
- Risk: BM25-on-leaves is not the paper's parametric STAIR. Mitigation: name it STAIR-lite and describe the missing LoRA/Mistral step.
- No GPU or API keys.

### Exit criteria

- pytest green.
- Demo walks query, ToC highlight, method comparison, validator, and citation.
- README states limitation (needs a ToC) and playbook fit.

### Validation and rollback

- Automated: `pytest -q`, `stair eval`.
- Manual: browser pass at 1440px and 375px.
- Rollback: this is a new repo; delete the directory if abandoned.

## Phase 2: ToC factory for uploaded documents

Status: Planned

### Outcome

Users upload markdown or PDF, get a candidate ToC, repair it, and only then index leaves.

### Included work

- PDF outline extraction with PyMuPDF (the paper's parser).
- Heading-based fallback when the PDF has no outline.
- ToC editor (rename, promote/demote, attach body spans).
- Validation gates that block indexing on error-level issues.
- Held-out gold queries generated from leaves for regression testing.

### Dependencies and risks

- PDFs without outlines fail the paper's assumption. That is the limitation; the UI must say so.
- PyMuPDF licensing (AGPL) must be an optional extra, not a default dependency.

### Exit criteria

- A PDF with an outline yields leaves that cover the body.
- A PDF without an outline is rejected or sent to the planned inducer, never silently chunked as if it were STAIR.

## Phase 3: Induced ToCs and optional parametric STAIR

Status: Planned

### Outcome

Unstructured playbooks get a proposed ToC (paper future work). Optional constrained generation with a local or remote LLM. Optional LoRA recipe documented, not necessarily trained here.

### Included work

- LLM-induced hierarchy with human accept/reject.
- Constrained decoding to the accepted leaf set.
- Prompt template matching Table 2 of the paper.
- Honest eval: playbook Recall@1 is not SearchTome.

### Dependencies and risks

- Induced ToCs can be wrong; validation and human review stay in the loop.
- Fine-tuning cost and licenses for Mistral weights.

### Exit criteria

- Induced ToC + validator + human accept produces a document the phase 1 retriever can query.
- Any LLM path still fails closed on illegal leaf ids.
