from fastapi.testclient import TestClient

from stair_rag.paths import repo_root
from stair_rag.server import app

client = TestClient(app)


def test_bootstrap_cites_the_paper() -> None:
    response = client.get("/api/bootstrap")
    assert response.status_code == 200
    body = response.json()
    assert body["paper"]["citation"]["arxiv"] == "2609.03874"
    assert body["paper"]["results"]["recall_at_1"]["STAIR"] == 82.6
    ids = [doc["id"] for doc in body["documents"]]
    assert ids[:3] == ["ransomware", "phishing", "siem-triage"]


def test_query_and_eval_endpoints() -> None:
    queried = client.post(
        "/api/query",
        json={"document_id": "ransomware", "query": "When do we isolate an encrypted host?"},
    )
    assert queried.status_code == 200
    stair = next(r for r in queried.json()["comparison"]["results"] if r["method"] == "stair")
    assert stair["selected"]["unit_id"] == "3.1"
    evaluated = client.get("/api/eval")
    assert evaluated.status_code == 200
    assert "Not SearchTome" in evaluated.json()["disclaimer"]


def test_toc_parse_valid_and_broken() -> None:
    valid = (repo_root() / "data/samples/valid-playbook.md").read_text(encoding="utf-8")
    ok = client.post("/api/toc/parse", json={"markdown": valid, "title": "Laptop"})
    assert ok.status_code == 200
    assert ok.json()["report"]["ok"] is True
    broken = (repo_root() / "data/samples/broken-playbook.md").read_text(encoding="utf-8")
    bad = client.post("/api/toc/parse", json={"markdown": broken, "title": "Broken"})
    assert bad.status_code == 200
    assert bad.json()["report"]["ok"] is False
