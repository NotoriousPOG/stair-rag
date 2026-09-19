from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from stair_rag.corpus import load_playbooks, load_source
from stair_rag.eval import evaluate_gold
from stair_rag.rag import answer_query
from stair_rag.retrievers import compare_query
from stair_rag.toc import document_from_markdown, validate_document


def _print_json(payload: object) -> None:
    json.dump(payload, sys.stdout, indent=2)
    sys.stdout.write("\n")


def _print_answer(payload: dict) -> None:
    path = " > ".join(payload["path"])
    title = payload["title"]
    if not title.startswith(payload["leaf_id"]):
        title = f"{payload['leaf_id']} {title}"
    sys.stdout.write(title + "\n")
    sys.stdout.write(f"{path}\n\n")
    sys.stdout.write(payload["answer"] + "\n\n")
    sys.stdout.write("Evidence\n")
    sys.stdout.write(payload["evidence"] + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="stair",
        description="STAIR RAG: retrieve a ToC leaf, then answer from that leaf only (Kumar et al., arXiv:2609.03874).",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    answer = sub.add_parser("answer", help="Retrieve a leaf and answer from its body.")
    answer.add_argument("document", help="Bundled playbook id or a markdown file with headings.")
    answer.add_argument("query")
    answer.add_argument("--json", action="store_true")

    compare = sub.add_parser("compare", help="Compare chunk BM25, leaf BM25, and STAIR-lite.")
    compare.add_argument("document")
    compare.add_argument("query")

    sub.add_parser("eval", help="Recall@1 on bundled gold queries.")

    validate = sub.add_parser("validate", help="Parse markdown and print a ToC report.")
    validate.add_argument("path", type=Path)

    args = parser.parse_args(argv)

    if args.cmd == "answer":
        try:
            doc = load_source(args.document)
            grounded = answer_query(doc, args.query)
        except (FileNotFoundError, ValueError) as exc:
            sys.stderr.write(str(exc) + "\n")
            return 1
        payload = grounded.model_dump()
        if args.json:
            _print_json(payload)
        else:
            _print_answer(payload)
        return 0

    if args.cmd == "compare":
        try:
            doc = load_source(args.document)
        except FileNotFoundError as exc:
            sys.stderr.write(str(exc) + "\n")
            return 1
        _print_json(compare_query(doc, args.query).model_dump())
        return 0

    if args.cmd == "eval":
        _print_json(evaluate_gold())
        return 0

    markdown = args.path.read_text(encoding="utf-8")
    doc = document_from_markdown(markdown, title=args.path.name)
    report = validate_document(doc)
    _print_json(
        {
            "title": doc.title,
            "leaf_ids": [n.id for n in doc.leaves()],
            "report": report.model_dump(),
        }
    )
    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
