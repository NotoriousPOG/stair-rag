from stair_rag.paper import paper_payload


def test_searchtome_numbers_match_the_paper() -> None:
    paper = paper_payload()
    r1 = paper["results"]["recall_at_1"]
    assert r1["STAIR"] == 82.6
    assert r1["DSI"] == 76.9
    assert r1["DPR"] == 68.7
    assert r1["BM25"] == 59.5
    assert r1["Mistral Instruct v0.2"] == 13.8
    assert paper["results"]["gain_over_dsi_recall_at_1"] == 7.4
    assert paper["results"]["stair_non_leaf_percent"] == 0.05
    assert paper["citation"]["arxiv"] == "2609.03874"
    assert paper["benchmark"]["books"] == 18
    assert paper["benchmark"]["domains"] == 6
