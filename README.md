# STAIR-RAG

A teaching repo for **STAIR** (STructure Aware Information Retriever): retrieve by table-of-contents leaf, not by length-based chunk. The demo runs on cybersecurity playbooks, where a ToC is something an IR team can actually write.

This is not a reproduction of the paper's Mistral LoRA. SearchTome scores below are the authors' reported numbers.

## Paper

Kumar, V., Pulivarthi, M., Kumar, V., Sen, J., Bhat, R. A., & Joshi, S. (2026). *STAIR (STructure Aware Information Retriever): A novel dataset and LLM based retriever for document structure augmentation*. arXiv:2609.03874. https://doi.org/10.48550/arXiv.2609.03874

On **SearchTome** (18 books, 6 domains), STAIR reports:

| Method | Recall@1 | Recall@3 | nDCG@3 |
| --- | ---: | ---: | ---: |
| Mistral Instruct v0.2 (no fine-tune) | 13.8 | 16.4 | 15.4 |
| BM25 | 59.5 | 77.6 | 70.1 |
| DPR (NV-Embed-v2) | 68.7 | 85.4 | 78.6 |
| Finetuned DSI | 76.9 | 85.3 | 81.9 |
| **STAIR** | **82.6** | **90.8** | **87.5** |

STAIR is about **7.4** absolute Recall@1 points above the next best system (DSI). Non-leaf generations stay under **0.05%**. Those figures are Kumar et al. (2026), not this demo.

## Why a ToC

Chunk RAG splits a long document into windows of N tokens. Neighboring sentences from different procedures compete, and the model never sees that "3.1 Isolate endpoints" sits under Containment. STAIR keeps the author's outline as the address space: given a query and the full ToC, emit one legal leaf, then read that section.

The paper's limitation is the same requirement: **you need a table of contents**. Unstructured dumps are out of scope until someone builds a ToC (the authors flag this, and list induced ToCs as future work).

## Why playbooks

Incident response playbooks already look like books: numbered phases, named procedures, clear leaf steps. A SOC can author or generate that outline without waiting for a publisher PDF. That makes STAIR a better fit for ransomware, phishing, and SIEM triage runbooks than for a folder of loose tickets.

## What this repo runs

**STAIR-lite** (local, no GPU):

1. Index each ToC leaf with its ancestor titles plus body.
2. Score the query with BM25 against those leaves only.
3. Fail closed if the winner is not a leaf.

Compared in the lab:

- **Chunk BM25**: classic length windows (structure discarded).
- **Leaf BM25**: one document per leaf, no ToC path in the index (rough analog of DSI identifiers).
- **STAIR-lite**: ToC path in the index, constrained to leaves.

## Demo

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest -q
.venv/bin/stair demo --host 127.0.0.1 --port 8765
```

Open http://127.0.0.1:8765

- **Method**: paper pipeline vs this demo.
- **Lab**: query a playbook, watch the ToC path, compare retrievers.
- **Workflow**: proposed playbook RAG loop, including planned PDF and induced-ToC work.
- **ToC**: create and validate an outline from markdown.
- **Paper**: citation, SearchTome table, qualitative examples, limitations.

```bash
.venv/bin/stair query ransomware "When do we isolate an encrypted host?"
.venv/bin/stair eval
.venv/bin/stair validate data/samples/broken-playbook.md
```

On the 16 bundled gold queries, STAIR-lite Recall@1 is 16/16, leaf BM25 is 15/16, chunk BM25 is 13/16. That is a tiny authored set for teaching. It is not SearchTome.

## Planned

- PDF outline extraction (PyMuPDF, as in the paper).
- Human-in-the-loop ToC repair before indexing.
- LLM-induced ToCs for documents that have no outline.
- Constrained generation with a real LLM; optional LoRA recipe.

Until those land, unstructured uploads are validated as markdown outlines, not magically chunked and called STAIR.

## License

MIT for this teaching code. The paper is CC BY 4.0. IBM, Mistral, and SearchTome are the authors' work; this repo only cites them.
