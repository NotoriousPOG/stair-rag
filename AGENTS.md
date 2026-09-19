# Project instructions

## Purpose and architecture

STAIR-RAG retrieves a table-of-contents leaf, then answers from that leaf only. It teaches Kumar et al., arXiv:2609.03874 (2026). It does not fine-tune Mistral.

Components:

- `src/stair_rag/`: ToC model, BM25, constrained leaf retriever, extractive generator, markdown parser, validator.
- `data/playbooks/`: ransomware, phishing, SIEM triage playbooks with gold queries.
- `data/paper/`: SearchTome citation metrics.
- `data/samples/`: markdown ToC fixtures.
- `docs/stair-overview.svg`: README diagram (correct Kumar citation; do not use Zhou et al. 2023).
- `tests/`: retriever, validator, gold-set, grounded-answer checks.

No GPU, no web UI, no paid API.

## Working boundaries

- Preserve unrelated changes.
- Keep secrets out of version control.
- Do not claim SearchTome Recall@1 of 82.6% as a result of this repo.
- Do not label STAIR-lite as the paper's LoRA-finetuned Mistral STAIR.
- Do not add a demo server unless asked.
- Require approval for GitHub push/publish.

## Versions

Verified 2026-09-19 from PyPI:

- Python >= 3.11 (developed on 3.14.7)
- pydantic==2.13.5
- pytest==9.1.1

## Commands and validation

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest -q
.venv/bin/stair answer ransomware "When do we isolate an encrypted host?"
.venv/bin/stair eval
.venv/bin/stair validate data/samples/broken-playbook.md
```

## Documentation routing

- Read `SPEC.md` for requirements and acceptance criteria.
- Read `ROADMAP.md` for phase order.
- Read `TASKS.md` for current work.
