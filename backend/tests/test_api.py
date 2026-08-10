from fastapi.testclient import TestClient
import pytest

from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def disable_live_gemini_for_api_tests(monkeypatch):
    """Keep API unit tests deterministic even when backend/.env contains a real key."""
    async def deterministic_enhancement(question, symbol, baseline, **kwargs):
        return baseline.model_copy(update={"response_mode": "retrieval"})

    monkeypatch.setattr("app.main.enhance_with_llm", deterministic_enhancement)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_curriculum_starts_at_foundations():
    response = client.get("/api/curriculum")
    assert response.status_code == 200
    modules = response.json()
    assert modules[0]["id"] == "foundation"
    assert modules[0]["concepts"][0]["title"] == "A company"


def test_mastery_does_not_advance_incorrect_answer():
    response = client.post(
        "/api/mastery/evaluate",
        json={"concept_id": "stock", "correct": False, "confidence": 5, "attempts": 1},
    )
    assert response.status_code == 200
    assert response.json()["state"] == "learning"


def test_mastery_rewards_correct_confident_first_attempt():
    response = client.post(
        "/api/mastery/evaluate",
        json={"concept_id": "stock", "correct": True, "confidence": 5, "attempts": 1},
    )
    assert response.status_code == 200
    assert response.json()["state"] == "mastered"
    assert response.json()["mastery_score"] == 1.0


def test_sources_are_restricted_to_curated_authorities():
    response = client.get("/api/trusted-sources")
    domains = {item["domain"] for item in response.json()}
    assert "sec.gov" in domains
    assert "investor.gov" in domains
    assert "finra.org" in domains


def test_ask_atlas_returns_grounded_beginner_answer_with_citations():
    response = client.post("/api/ask", json={"question": "What is a stock?"})
    assert response.status_code == 200
    body = response.json()
    assert body["grounded"] is True
    assert "ownership" in body["answer"]
    assert body["citations"][0]["url"].startswith("https://")
    assert body["intent"] == "market_learning"


def test_ask_atlas_accepts_recent_session_context():
    response = client.post(
        "/api/ask",
        json={
            "question": "What about the profit?",
            "symbol": "AAPL",
            "history": [
                {"role": "user", "text": "Explain Apple's revenue."},
                {"role": "atlas", "text": "Revenue is sales before expenses."},
            ],
        },
    )
    assert response.status_code == 200
    assert response.json()["intent"] in {"company_research", "company_learning"}


def test_ask_atlas_refuses_buy_recommendation():
    body = client.post("/api/ask", json={"question": "Should I buy Apple?", "symbol": "AAPL"}).json()
    assert body["grounded"] is False
    assert "can’t recommend" in body["answer"]


def test_company_research_uses_primary_and_regulatory_evidence():
    response = client.get("/api/company/NVDA")
    assert response.status_code == 200
    body = response.json()
    assert body["symbol"] == "NVDA"
    assert len(body["citations"]) == 2


def test_unknown_company_returns_404():
    assert client.get("/api/company/UNKNOWN").status_code == 404


def test_graph_question_gets_direct_explanation():
    body = client.post("/api/ask", json={"question": "What does this graph mean?", "symbol": "AAPL"}).json()
    assert "plots price over time" in body["answer"]
    assert body["citations"]


def test_unknown_symbol_is_not_given_invented_company_facts():
    body = client.post("/api/ask", json={"question": "How does it make money?", "symbol": "HDFC"}).json()
    assert "does not yet have a verified company profile" in body["answer"]


def test_market_cap_question_gets_definition():
    body = client.post("/api/ask", json={"question": "What is market cap?"}).json()
    assert "share price multiplied" in body["answer"]


def test_atlas_answers_product_identity_without_creator_name():
    body = client.post("/api/ask", json={"question": "Who created you?"}).json()
    assert "I'm Ask ATLAS" in body["answer"]
    assert "Vinaya" not in body["answer"]


def test_who_are_you_is_not_out_of_scope():
    body = client.post("/api/ask", json={"question": "Hi who are you?"}).json()
    assert "I'm Ask ATLAS" in body["answer"]
    assert "outside ATLAS" not in body["answer"]


def test_atlas_rejects_unrelated_personal_chat():
    body = client.post("/api/ask", json={"question": "Can I get your phone number?"}).json()
    assert body["grounded"] is False
    assert "stock-market learning scope" in body["answer"]
    assert body["intent"] == "out_of_scope"


def test_atlas_accepts_broad_finance_learning_question():
    body = client.post(
        "/api/ask",
        json={"question": "Why can revenue increase while profit decreases?"},
    ).json()
    assert "outside ATLAS" not in body["answer"]


def test_adaptive_mastery_increases_after_correct_answer():
    body = client.post(
        "/api/adaptive/update",
        json={
            "concept_id": "stock",
            "correct": True,
            "confidence": 4,
            "previous_mastery": 0.2,
            "attempts": 1,
        },
    ).json()
    assert body["mastery_probability"] > 0.2
    assert body["state"] in {"learning", "comfortable", "mastered"}


def test_adaptive_recommendation_respects_prerequisites():
    body = client.post(
        "/api/adaptive/recommend",
        json={"mastery": {"company": 0.9}, "attempts": {"company": 1}},
    ).json()
    assert body["next_concept_id"] == "stock"
    assert body["mastered_count"] == 1
    assert body["total_concepts"] == 24


def test_unknown_research_symbol_returns_safe_primary_source_path():
    body = client.get("/api/research/UNKNOWN").json()
    assert body["available"] is False
    assert body["source"].startswith("SEC EDGAR")
