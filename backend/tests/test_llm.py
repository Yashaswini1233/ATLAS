import asyncio
import httpx

from app.llm import enhance_with_llm
from app.models import AskResponse, Citation

RealAsyncClient = httpx.AsyncClient


def baseline() -> AskResponse:
    return AskResponse(
        answer="Revenue is the money a company earns before expenses.",
        citations=[
            Citation(
                title="Stocks - Investor.gov",
                source="SEC",
                url="https://www.investor.gov/",
            )
        ],
    )


def test_missing_key_uses_retrieval(monkeypatch):
    monkeypatch.delenv("ATLAS_GEMINI_API_KEY", raising=False)
    monkeypatch.setattr("app.llm.dotenv_values", lambda _: {})

    result = asyncio.run(enhance_with_llm("What is revenue?", "AAPL", baseline()))

    assert result.response_mode == "retrieval"
    assert result.service_notice is not None


def test_complete_gemini_answer_is_used(monkeypatch):
    monkeypatch.setenv("ATLAS_GEMINI_API_KEY", "test-key")

    async def handler(request: httpx.Request) -> httpx.Response:
        payload = __import__("json").loads(request.content)
        generation = payload["generationConfig"]
        assert generation["maxOutputTokens"] == 4096
        assert generation["thinkingConfig"]["thinkingLevel"] == "low"
        return httpx.Response(
            200,
            request=request,
            json={
                "candidates": [
                    {
                        "finishReason": "STOP",
                        "content": {"parts": [{"text": "Revenue can rise while profit falls when expenses rise faster."}]},
                    }
                ]
            },
        )

    monkeypatch.setattr(
        "app.llm.httpx.AsyncClient",
        lambda **_: RealAsyncClient(transport=httpx.MockTransport(handler)),
    )

    result = asyncio.run(
        enhance_with_llm("Why can revenue rise while profit falls?", "AAPL", baseline())
    )

    assert result.response_mode == "gemini"
    assert result.service_notice is None
    assert result.answer.endswith("expenses rise faster.")


def test_truncated_gemini_answer_is_never_shown(monkeypatch):
    monkeypatch.setenv("ATLAS_GEMINI_API_KEY", "test-key")

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            request=request,
            json={
                "candidates": [
                    {
                        "finishReason": "MAX_TOKENS",
                        "content": {"parts": [{"text": "Think of **revenue"}]},
                    }
                ]
            },
        )

    monkeypatch.setattr(
        "app.llm.httpx.AsyncClient",
        lambda **_: RealAsyncClient(transport=httpx.MockTransport(handler)),
    )

    result = asyncio.run(enhance_with_llm("Explain revenue", "AAPL", baseline()))

    assert result.response_mode == "retrieval"
    assert result.answer == baseline().answer
    assert "incomplete" in result.service_notice


def test_general_conversation_can_reach_gemini(monkeypatch):
    monkeypatch.setenv("ATLAS_GEMINI_API_KEY", "test-key")

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            request=request,
            json={
                "candidates": [
                    {
                        "finishReason": "STOP",
                        "content": {"parts": [{"text": "I'm doing well and ready to help with the market."}]},
                    }
                ]
            },
        )

    monkeypatch.setattr(
        "app.llm.httpx.AsyncClient",
        lambda **_: RealAsyncClient(transport=httpx.MockTransport(handler)),
    )
    conversational = AskResponse(
        answer="Fallback",
        citations=[],
        intent="general_conversation",
    )
    result = asyncio.run(enhance_with_llm("Hope your day is going well", None, conversational))
    assert result.response_mode == "gemini"
    assert "doing well" in result.answer
