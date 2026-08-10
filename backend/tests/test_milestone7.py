from app.models import ResearchMetric, ResearchSnapshot
from app.rag import answer_question, classify_question
from app.research_intelligence import build_research_intelligence, compare_snapshots


def snapshot(symbol: str, multiplier: float = 1.0) -> ResearchSnapshot:
    values = {
        "revenue": 100.0,
        "net-income": 20.0,
        "assets": 200.0,
        "liabilities": 80.0,
        "cash": 40.0,
        "operating-cash-flow": 30.0,
    }
    return ResearchSnapshot(
        symbol=symbol,
        company_name=symbol,
        available=True,
        source_url="https://data.sec.gov/example",
        fetched_at="2026-08-06T00:00:00Z",
        metrics=[
            ResearchMetric(key=key, label=key, value=value * multiplier, period="2026-06-30")
            for key, value in values.items()
        ],
    )


def test_social_wellbeing_is_not_rejected():
    response = answer_question("how are you?")
    assert classify_question("how are you?") == "social"
    assert response.intent == "social"
    assert "doing well" in response.answer
    assert "outside ATLAS" not in response.answer


def test_social_greeting_and_thanks_work():
    assert answer_question("Hi!").intent == "social"
    assert answer_question("Thank you").intent == "social"


def test_unrelated_personal_request_stays_out_of_scope():
    response = answer_question("Can I get your phone number?")
    assert response.intent == "out_of_scope"
    assert response.grounded is False


def test_research_intelligence_derives_beginner_ratios():
    result = build_research_intelligence(snapshot("TEST"))
    values = {metric.key: metric.value for metric in result.derived_metrics}
    assert result.quality.completeness_percent == 100
    assert result.quality.status == "ready"
    assert values["net-margin"] == 20.0
    assert values["liabilities-assets"] == 40.0
    assert values["operating-cash-margin"] == 30.0


def test_company_comparison_preserves_both_evidence_sets():
    comparison = compare_snapshots(snapshot("ONE"), snapshot("TWO", 2.0))
    revenue = next(metric for metric in comparison.metrics if metric.key == "revenue")
    assert revenue.left_value == 100.0
    assert revenue.right_value == 200.0
