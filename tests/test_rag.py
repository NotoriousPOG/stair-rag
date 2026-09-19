from pathlib import Path

import pytest

from stair_rag.corpus import get_document, load_source
from stair_rag.paths import repo_root
from stair_rag.rag import answer_query
from stair_rag.toc import document_from_markdown


def test_answer_is_grounded_in_the_retrieved_leaf() -> None:
    doc = get_document("ransomware")
    result = answer_query(doc, "When do we isolate an encrypted host?")
    assert result.leaf_id == "3.1"
    assert result.path[0] == "Containment"
    assert "EDR network-contain" in result.evidence
    assert result.answer
    assert result.answer in result.evidence or all(
        sentence in result.evidence for sentence in result.answer.split(". ") if sentence
    )


def test_markdown_playbook_answers() -> None:
    path = repo_root() / "data/samples/valid-playbook.md"
    doc = load_source(str(path))
    result = answer_query(doc, "When do we revoke SSO sessions?")
    assert result.leaf_id == "1.2"
    assert "Revoke VPN" in result.evidence


def test_invalid_toc_refuses_to_answer() -> None:
    text = (repo_root() / "data/samples/broken-playbook.md").read_text(encoding="utf-8")
    doc = document_from_markdown(text, title="Broken")
    with pytest.raises(ValueError, match="ToC is not usable"):
        answer_query(doc, "How do we isolate?")
