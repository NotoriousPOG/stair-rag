# Project specification

## Problem and users

Length-based RAG chunks throw away the table of contents that already organizes long operational documents. STAIR (Kumar, Pulivarthi, Kumar, Sen, Bhat, and Joshi, 2026) treats ToC leaf sections as the retrieval unit, conditions an LLM on the full ToC, and constrains generation to valid leaves. On SearchTome (18 books, 6 domains) STAIR reports Recall@1 of 82.6% versus 76.9% for finetuned DSI (about 7.4% absolute gain), 68.7% for DPR, 59.5% for BM25, and 13.8% for out-of-the-box Mistral Instruct v0.2, with non-leaf generations under 0.05%.

The paper's limitation is real: evaluation requires a global structure. Cybersecurity playbooks are a practical fit because authors already write numbered procedures (preparation, detection, containment, recovery). This repo teaches the method, cites those results, and runs a local demo on playbooks.

Intended users: AI engineers and SOC/IR practitioners who need to see why ToC routing differs from chunk RAG, and how to test, create, and validate ToCs before retrieval.

## Required behavior and user experience

1. Cite Kumar et al., arXiv:2609.03874, DOI 10.48550/arXiv.2609.03874, with SearchTome metrics labeled as the paper's numbers.
2. Explain STAIR in three stages: ingest section text against ToC titles, train or score a query plus full ToC to a leaf, constrain output to valid leaves.
3. Run a live lab on cybersecurity playbooks: query, highlight the ToC path, retrieve the leaf, compare chunk BM25, leaf BM25 (DSI analog), and STAIR-style constrained ToC scoring.
4. Visualize the proposed playbook workflow: author or upload, extract ToC, validate, index leaves, query, cite the section in the answer.
5. Let the user create and validate a ToC from uploaded or pasted markdown. Report empty leaves, missing parents, duplicate titles, numbering gaps, and coverage.
6. Mark PDF outline extraction, LLM-induced ToCs for unstructured files, and LoRA fine-tuning as planned, not as working features.
7. Never return a non-leaf as a STAIR hit. Invalid identifiers fail closed.
8. Accessibility: keyboard nav, visible focus, 14px minimum type, contrast on IBM Blue/charcoal, `prefers-reduced-motion` disables path animation.

## Architecture and data flow

```
markdown or authored JSON
        |
        v
   ToC tree (nodes, leaves, content)
        |
        +--> validator (errors/warnings)
        |
        +--> indexes
               chunk BM25  (length windows over reading order)
               leaf BM25   (leaf text only; analog of DSI identifiers)
               STAIR-lite  (query scored against path + title + leaf, leaves only)
        |
        v
   top-1 unit + section text
```

The FastAPI process serves `/api/*` and the static lab. No database. No auth. Uploaded markdown stays in memory for the request.

Trust boundary: treat uploaded markdown as untrusted text. Do not execute it. Cap size. Do not follow links.

## Versions, performance, and compatibility

- Python >= 3.11.
- fastapi 0.141.1, uvicorn 0.53.0, pydantic 2.13.5 (PyPI, 2026-09-19).
- Offline by default. Gold-set evaluation should finish in under two seconds on the bundled playbooks.
- Demo is a local lab, not a multi-user production service.

## Non-goals

- Reproducing SearchTome training or the Mistral-7B LoRA from the paper.
- Claiming 82.6% Recall@1 on playbooks.
- Shipping Elasticsearch, vector databases, or paid LLM calls in phase 1.
- Auto-extracting ToCs from arbitrary PDFs (planned).
- Generating a ToC for unstructured blobs with an LLM (planned; also the paper's future work).
- Publishing to GitHub unless asked.

## Acceptance criteria

- Paper citation, SearchTome table, 82.6% / 7.4% / baseline numbers, hallucination < 0.05%, and the ToC limitation appear in the UI and README with the arXiv id.
- STAIR-lite top-1 is always a leaf on bundled documents.
- Bundled gold queries: STAIR-lite Recall@1 is at least as high as chunk BM25, and is recorded by `stair eval`.
- Markdown ToC parser + validator catch empty leaves, missing parents, and duplicate node ids on `data/samples/broken-playbook.md`.
- Demo pages Method, Lab, Workflow, ToC, and Paper are reachable and internally consistent.
- `pytest` passes.

## Unresolved questions

- None blocking phase 1. PDF ToC extraction library choice (PyMuPDF, matching the paper) is deferred to a later phase.
