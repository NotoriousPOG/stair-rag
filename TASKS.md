# Project tasks

## Current phase

Phase 1: README diagram and STAIR RAG CLI.

## Completed

- [x] Cite STAIR with SearchTome numbers in README and `data/paper/searchtome.json`.
  - Evidence: `tests/test_paper.py`.

- [x] Constrained leaf retriever on playbooks.
  - Evidence: `stair eval` STAIR-lite 16/16, leaf BM25 15/16, chunk BM25 13/16 on the authored gold set.

- [x] Markdown ToC validate.
  - Evidence: `tests/test_toc.py`.

- [x] Remove web demo. README diagram + `stair answer`.
  - Evidence: no `demo/` or FastAPI. `tests/test_rag.py`. SVG cites Kumar et al. 2026, not Zhou 2023.

## Remaining in later phases

- PDF outline extraction.
- LLM-induced ToC.
- Parametric STAIR / constrained LLM generation.
