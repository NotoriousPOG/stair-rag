# Project specification

## Problem and users

Length-based RAG chunks throw away the table of contents that already organizes long operational documents. STAIR (Kumar, Pulivarthi, Kumar, Sen, Bhat, and Joshi, 2026) treats ToC leaf sections as the retrieval unit. On SearchTome, STAIR reports Recall@1 of 82.6% versus 76.9% for finetuned DSI (about 7.4 points), 68.7% for DPR, 59.5% for BM25, and 13.8% for out-of-the-box Mistral Instruct v0.2, with non-leaf generations under 0.05%.

The limitation is that a global structure must exist. Cybersecurity playbooks already have numbered procedures. This repo cites the paper, shows the method in `docs/stair-overview.svg`, and runs STAIR RAG (leaf retrieve, then answer from that leaf) on playbooks and markdown.

Intended users: AI engineers and SOC/IR practitioners.

## Required behavior and user experience

1. README cites Kumar et al., arXiv:2609.03874, with SearchTome metrics labeled as the paper's numbers. Do not cite Zhou et al. 2023.
2. README includes `docs/stair-overview.svg`: chunk RAG vs STAIR, 82.6% / +7.4, playbook fit, proposed generate-and-validate ToC (marked proposed).
3. `stair answer` retrieves one legal leaf and produces an extractive answer using only that leaf's sentences.
4. `stair validate` reports empty leaves, missing parents, duplicate titles, and coverage on markdown.
5. Invalid ToCs refuse to answer.
6. Generate-ToC for unstructured PDFs, LLM-induced outlines, and Mistral LoRA are planned, not implemented.

## Architecture and data flow

```
playbook JSON or markdown headings
        |
        v
   ToC tree -> validator
        |
        v
   STAIR-lite (query scored against path + title + leaf; leaves only)
        |
        v
   extractive answer from the winning leaf
```

No web server. Markdown files are untrusted text: do not execute them.

## Versions, performance, and compatibility

- Python >= 3.11.
- pydantic 2.13.5, pytest 9.1.1 (PyPI, 2026-09-19).
- Offline. Gold-set eval under two seconds.

## Non-goals

- Web demo or FastAPI UI.
- Reproducing SearchTome training or the Mistral LoRA.
- Claiming 82.6% Recall@1 on playbooks.
- Paid LLM calls in this phase.
- Auto ToC for unstructured PDFs (planned).

## Acceptance criteria

- README diagram and table include 82.6, 7.4, BM25 59.5, DPR 68.7, DSI 76.9, Mistral 13.8, arXiv:2609.03874.
- `stair answer ransomware "When do we isolate an encrypted host?"` returns leaf 3.1 and an answer drawn from that leaf.
- Broken markdown cannot be answered.
- `pytest` passes.

## Unresolved questions

- None blocking. PDF ToC extraction (PyMuPDF) remains phase 2.
