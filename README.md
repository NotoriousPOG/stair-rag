# STAIR-RAG

Retrieve a **table of contents leaf**, then answer from that section only.

This is a teaching implementation of STAIR (STructure Aware Information Retriever). It is not a fine-tune of Mistral, and it is not a reproduction of SearchTome.

![How STAIR retrieval works compared with length-chunk RAG, plus a proposed generate-and-validate ToC pipeline](docs/stair-overview.svg)

![Generated ToC validation roadmap: parse headings, generate a candidate ToC, check coverage, hierarchy, and heading-to-text alignment, then use STAIR or fall back](docs/toc-validation-roadmap.svg)

## Paper

Kumar, V., Pulivarthi, M., Kumar, V., Sen, J., Bhat, R. A., & Joshi, S. (2026). *STAIR (STructure Aware Information Retriever): A novel dataset and LLM based retriever for document structure augmentation*. arXiv:2609.03874. https://doi.org/10.48550/arXiv.2609.03874

On **SearchTome** (18 books, 6 domains) the authors report:

| Method | Recall@1 | Recall@3 | nDCG@3 |
| --- | ---: | ---: | ---: |
| Mistral Instruct v0.2 (no fine-tune) | 13.8 | 16.4 | 15.4 |
| BM25 | 59.5 | 77.6 | 70.1 |
| DPR (NV-Embed-v2) | 68.7 | 85.4 | 78.6 |
| Finetuned DSI | 76.9 | 85.3 | 81.9 |
| **STAIR** | **82.6** | **90.8** | **87.5** |

STAIR is about **7.4** Recall@1 points above DSI. Non-leaf generations stay under **0.05%**. Those numbers are Kumar et al. (2026), not this repo.

## How it works

Length-based RAG slices a document into windows. Neighboring procedures compete, and the hit has no official name.

STAIR keeps the outline as the address space:

1. Index each **leaf** with its ancestor titles and body.
2. Score the query against those leaves only.
3. Fail closed if the winner is not a legal leaf.
4. Generate the answer **only from that leaf**.

The paper's limitation is real: **you need a table of contents**. Incident-response playbooks already have one (preparation, detection, containment, recovery), so they are a natural corpus.

Generating a ToC for unstructured files, then validating it, is the proposed extension. **Shipped today:** markdown heading parse, hierarchy checks, fail-closed validate, leaf retrieval, extractive answer. **Not shipped:** LLM-generated ToCs, coverage/alignment thresholds, and the flat vs native vs generated experiment.

## Run

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest -q
```

Answer a playbook question (retrieve leaf, then grounded extractive answer):

```bash
.venv/bin/stair answer ransomware "When do we isolate an encrypted host?"
.venv/bin/stair answer phishing "A CFO got an email from the CEO to wire money today. What do we do first?"
.venv/bin/stair answer data/samples/valid-playbook.md "When do we revoke SSO sessions?"
```

Check a ToC before indexing:

```bash
.venv/bin/stair validate data/samples/broken-playbook.md
.venv/bin/stair eval
```

`stair compare` prints chunk BM25 vs leaf BM25 vs STAIR-lite for the same query.

## What this is not

- Not the paper's LoRA on Mistral-7B-Instruct-v0.2.
- Not SearchTome 82.6% Recall@1.
- Not a web app. The diagram above is the explainer. The CLI is the project.

## License

MIT for this code. The paper is CC BY 4.0.
