from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from stair_rag.corpus import get_document, load_playbooks
from stair_rag.eval import evaluate_gold
from stair_rag.retrievers import compare_query
from stair_rag.toc import document_from_markdown, validate_document


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="stair",
        description="STAIR-lite teaching CLI (Kumar et al., arXiv:2609.03874).",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    demo = sub.add_parser("demo", help="Run the local web lab.")
    demo.add_argument("--host", default="127.0.0.1")
    demo.add_argument("--port", type=int, default=8765)

    query = sub.add_parser("query", help="Compare retrievers on a bundled playbook.")
    query.add_argument("document_id", choices=sorted(load_playbooks().keys()))
    query.add_argument("text")

    sub.add_parser("eval", help="Recall@1 on bundled gold queries.")

    validate = sub.add_parser("validate", help="Parse markdown and print a ToC report.")
    validate.add_argument("path", type=Path)

    args = parser.parse_args(argv)

    if args.cmd == "demo":
        import uvicorn
        from stair_rag.server import app

        uvicorn.run(app, host=args.host, port=args.port)
        return 0

    if args.cmd == "query":
        doc = get_document(args.document_id)
        payload = compare_query(doc, args.text).model_dump()
        json.dump(payload, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 0

    if args.cmd == "eval":
        json.dump(evaluate_gold(), sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 0

    markdown = args.path.read_text(encoding="utf-8")
    doc = document_from_markdown(markdown, title=args.path.name)
    report = validate_document(doc)
    json.dump(
        {
            "title": doc.title,
            "leaf_ids": [n.id for n in doc.leaves()],
            "report": report.model_dump(),
        },
        sys.stdout,
        indent=2,
    )
    sys.stdout.write("\n")
    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
