from app.vector_retrieval import retrieve_knowledge


def test_vector_retrieval_maps_earnings_language_to_profit_evidence():
    results = retrieve_knowledge("How do earnings relate to company profit?", top_k=2)
    assert results
    combined = " ".join(item["title"].lower() + " " + item["text"].lower() for item in results)
    assert "profit" in combined or "earnings" in combined


def test_vector_retrieval_returns_no_evidence_for_unrelated_query():
    assert retrieve_knowledge("penguin astronomy violin", top_k=2) == []
