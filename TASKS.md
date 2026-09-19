# Project tasks

## Current phase

Phase 1 complete. Next work is ROADMAP phase 2 (PDF ToC factory).

## Completed

- [x] Cite STAIR and ship SearchTome numbers as paper results.
  - Evidence: `tests/test_paper.py` and Paper tab in Playwright (arXiv:2609.03874, Recall@1 82.6 / DSI 76.9 / DPR 68.7 / BM25 59.5 / Mistral 13.8, +7.4, non-leaf < 0.05%).
  - Skipped: none.

- [x] Implement ToC retrieval engine (chunk, leaf, STAIR-lite) and playbook corpus.
  - Evidence: `pytest` 11 passed. `stair eval` on 16 gold queries: STAIR-lite 16/16, leaf BM25 15/16, chunk BM25 13/16. Lab query landed on phishing 3.2.
  - Residual risk: local gold set is authored, not SearchTome.

- [x] Markdown ToC create/validate workshop.
  - Evidence: broken sample reports empty-leaf, duplicate-title, parent-body; valid sample reports "ToC is usable. 3 leaves".
  - Skipped: PDF upload (planned).

- [x] Visual method, workflow, and lab UI.
  - Evidence: Playwright at 1440x900 and 375x812. Tabs Method, Lab, Workflow, ToC, Paper. Planned cards labeled Planned.
  - Residual risk: STAIR-lite is BM25-on-leaves, not the paper LoRA.
