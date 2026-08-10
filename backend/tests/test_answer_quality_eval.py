"""Small deterministic evaluation set for Ask ATLAS routing and retrieval quality.

These checks are intentionally provider-independent: they validate the grounded
ATLAS layer even when a Gemini quota or network connection is unavailable.
"""

import pytest

from app.rag import answer_question


@pytest.mark.parametrize(
    ("question", "expected_phrase"),
    [
        ("What is a stock?", "ownership"),
        ("What is market cap?", "share price multiplied"),
        ("What is a P/E ratio?", "earnings per share"),
        ("Why can revenue rise while profit falls?", "costs"),
        ("Why does cash flow matter?", "actual cash"),
        ("What does volatility mean?", "price"),
        ("Why should I diversify a portfolio?", "concentration risk"),
        ("What is a 10-K filing?", "annual SEC filing"),
    ],
)
def test_beginner_finance_golden_questions(question: str, expected_phrase: str):
    result = answer_question(question)

    assert result.grounded is True
    assert expected_phrase.lower() in result.answer.lower()
    assert result.citations


def test_company_specific_answer_keeps_primary_sources():
    result = answer_question("How does this company make money?", "MSFT")

    assert result.grounded is True
    assert any("sec.gov" in citation.url for citation in result.citations)
    assert "Microsoft" in result.answer


def test_personal_chat_stays_outside_product_scope():
    result = answer_question("Are you single?")

    assert result.grounded is False
    assert "outside ATLAS" in result.answer


@pytest.mark.parametrize(
    "question",
    [
        "Hope your day is going well",
        "Could you help me think through a question?",
        "I am confused and could use some help",
        "Could we talk for a minute?",
    ],
)
def test_unseen_conversation_shapes_are_not_hard_rejected(question: str):
    result = answer_question(question)

    assert result.intent == "general_conversation"
    assert result.grounded is True
    assert "outside ATLAS" not in result.answer
