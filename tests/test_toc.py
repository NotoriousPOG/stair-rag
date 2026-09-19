from pathlib import Path

from stair_rag.paths import repo_root
from stair_rag.toc import document_from_markdown, validate_document


def test_valid_markdown_builds_leaves() -> None:
    text = (repo_root() / "data/samples/valid-playbook.md").read_text(encoding="utf-8")
    doc = document_from_markdown(text, title="Lost laptop")
    report = validate_document(doc)
    assert report.ok
    assert [n.id for n in doc.leaves()] == ["1.1", "1.2", "1.3"]
    assert doc.nodes["1.2"].title == "Contain identity"


def test_broken_markdown_fails_validation() -> None:
    text = (repo_root() / "data/samples/broken-playbook.md").read_text(encoding="utf-8")
    doc = document_from_markdown(text, title="Broken")
    report = validate_document(doc)
    codes = {issue.code for issue in report.issues}
    assert not report.ok
    assert "empty-leaf" in codes
    assert "duplicate-title" in codes
    assert "parent-body" in codes


def test_missing_headings_raise() -> None:
    try:
        document_from_markdown("no headings here")
    except ValueError as exc:
        assert "heading" in str(exc).lower()
    else:
        raise AssertionError("expected ValueError")
