import os
from pathlib import Path

import httpx
from dotenv import dotenv_values, load_dotenv

from .models import AskResponse, ConversationTurn

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(ENV_FILE)


def _setting(name: str, default: str | None = None) -> str | None:
    """Read backend settings even when Uvicorn starts from another directory."""
    return os.getenv(name) or dotenv_values(ENV_FILE).get(name) or default


SYSTEM_PROMPT = """You are Ask ATLAS, a patient stock-market teacher for absolute beginners.
Answer the user's exact question in plain language. Use the supplied grounded draft and sources.
You may explain general finance concepts using your knowledge, but never invent current company facts,
prices, citations, or financial results. For current or company-specific claims, use only the supplied
evidence. If evidence is insufficient, say what is unknown and explain how to verify it. Never recommend
buying or selling a security. Keep the answer focused, beginner-friendly, and under 220 words.
Do not greet the user, introduce yourself, repeat the question, or start with phrases such as Hi, Hello,
Welcome, or 'As Ask ATLAS'. Start directly with the explanation. Only answer questions related to stocks,
public companies, markets, trading and investing concepts, financial statements, valuation, portfolio risk,
or investment research. ATLAS is not a general-purpose personal-chat assistant."""


async def enhance_with_llm(
    question: str,
    symbol: str | None,
    baseline: AskResponse,
    learner_level: str | None = None,
    current_concept: str | None = None,
    history: list[ConversationTurn] | None = None,
) -> AskResponse:
    # Product-identity answers are deterministic so the provider model never
    # introduces itself as Gemini or exposes creator/personal information.
    if baseline.intent in {"atlas_identity", "social"}:
        return baseline.model_copy(update={"response_mode": "retrieval"})
    if baseline.grounded is False:
        return baseline.model_copy(update={"response_mode": "safety"})

    api_key = _setting("ATLAS_GEMINI_API_KEY")
    if not api_key:
        return baseline.model_copy(
            update={
                "response_mode": "retrieval",
                "service_notice": "Gemini is not configured; showing verified ATLAS reference material.",
            }
        )

    model = _setting("ATLAS_GEMINI_MODEL", "gemini-3.5-flash")
    base_url = _setting(
        "ATLAS_GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta"
    ).rstrip("/")
    evidence = "\n".join(
        f"- {citation.title} ({citation.source}): {citation.url}"
        for citation in baseline.citations
    )
    recent_history = "\n".join(
        f"{turn.role.upper()}: {turn.text}" for turn in (history or [])[-6:]
    )
    user_prompt = (
        f"Question: {question}\n"
        f"Current company symbol: {symbol or 'none'}\n"
        f"Learner level: {learner_level or 'absolute beginner'}\n"
        f"Current learning concept: {current_concept or 'not specified'}\n"
        f"Recent conversation (context only; answer the current question):\n{recent_history or '- none'}\n"
        f"Grounded draft: {baseline.answer}\n"
        f"Available sources:\n{evidence or '- No verified source available'}"
    )

    try:
        async with httpx.AsyncClient(timeout=25) as client:
            response = await client.post(
                f"{base_url}/models/{model}:generateContent",
                headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
                json={
                    "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
                    "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                    # Gemini 3.5 Flash thinks before answering. A low thinking
                    # level is enough for beginner explanations and leaves a
                    # generous output budget for the visible answer.
                    "generationConfig": {
                        "maxOutputTokens": 4096,
                        "thinkingConfig": {"thinkingLevel": "low"},
                    },
                },
            )
            response.raise_for_status()
            candidate = response.json()["candidates"][0]
            finish_reason = candidate.get("finishReason")
            parts = candidate["content"]["parts"]
            answer = "".join(part.get("text", "") for part in parts).strip()
            # Never present a visibly truncated model response as a completed
            # Ask ATLAS answer. The retrieval response is safer than half an
            # explanation if the provider ever exhausts its output budget.
            if answer and finish_reason != "MAX_TOKENS":
                return baseline.model_copy(
                    update={"answer": answer, "response_mode": "gemini", "service_notice": None}
                )
            if finish_reason == "MAX_TOKENS":
                return baseline.model_copy(
                    update={
                        "response_mode": "retrieval",
                        "service_notice": "Gemini returned an incomplete response; showing verified ATLAS reference material instead.",
                    }
                )
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError):
        return baseline.model_copy(
            update={
                "response_mode": "retrieval",
                "service_notice": "Gemini is temporarily unavailable; showing verified ATLAS reference material.",
            }
        )
    return baseline.model_copy(update={"response_mode": "retrieval"})
