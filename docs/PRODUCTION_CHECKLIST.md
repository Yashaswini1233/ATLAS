# ATLAS production checklist

## Before a release

- Keep `ATLAS_GEMINI_API_KEY` out of Git and release archives.
- Run `python -m pytest -q` from `backend/`.
- Run `npm run lint` and `npm run build` from `frontend/`.
- Confirm `/health` reports the expected API version.
- Verify Ask ATLAS with finance, company-research, conversational, safety and unrelated-query cases.
- Verify SEC evidence links and reporting periods before presenting company comparisons.

## Runtime behavior

- Gemini handles semantic question scope when a key is configured.
- The local retrieval layer remains the fallback when Gemini is unavailable.
- Current company facts must come from linked evidence; the LLM must not invent current values.
- ATLAS never provides a personalized buy/sell recommendation.
- Request logs contain route/status/timing metadata, not user question text or secrets.

## Container run

From the project root, after placing the Gemini key only in `backend/.env`:

```text
docker compose up --build
```

Backend: `http://127.0.0.1:8000`

Frontend: `http://localhost:3000`
