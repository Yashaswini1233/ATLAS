# ATLAS architecture — Milestone 5

ATLAS is built in layers so every technology serves the beginner-learning product rather than appearing only as a résumé keyword.

## 1. Experience layer

- Next.js + React screen-based interface
- 4 modules / 24 concepts with explanation, why-it-matters context, example, takeaway and knowledge check
- live/delayed stock chart explorer with a clearly marked demo fallback
- one global Ask ATLAS entry point with a fresh conversation on every reopen
- device-local learning progress

## 2. Learning intelligence

- explicit prerequisite graph
- interpretable adaptive mastery updates
- prerequisite-aware next-topic recommendations
- repeated evidence instead of a single-answer “mastered” label

This transparent baseline is intentionally preferable to training a black-box learner model on fabricated student data. Real interaction data can later be used to benchmark learned personalization against it.

## 3. Trusted retrieval + LLM layer

- curated SEC, Investor.gov, FINRA and company investor-relations sources
- deterministic retrieval fallback for common beginner questions
- Gemini enhancement for flexible explanations when configured
- context passed from the active lesson/company into Ask ATLAS
- source citations retained in the UI
- identity, scope and no-buy/sell safety routing before the LLM
- incomplete/provider-failed LLM responses fall back to verified ATLAS material

## 4. Financial-data pipeline

- official SEC Company Facts/XBRL ingestion for starter companies
- stable ticker-to-CIK mapping
- normalization of filing-backed revenue, net income, assets, liabilities, cash and operating-cash-flow facts
- filing period, filing date and primary-source URL retained for traceability
- safe fallback when SEC structured data is unavailable

This is a small but real data-engineering pipeline: ingest → validate/select → normalize → expose through FastAPI → explain in the UI.

## 5. Evaluation and production-quality layer

- pytest API/regression tests
- provider-independent golden-question evaluation set for beginner answer quality
- grounding checks for company-specific answers
- identity and personal-chat safety tests
- Gemini completion/truncation tests using mocked transport
- frontend ESLint, TypeScript and production-build validation

## Service boundary

- FastAPI exposes curriculum, adaptive-learning, company-research, Ask ATLAS and trusted-source endpoints.
- Next.js owns the interactive learner experience and stock-data proxy.
- Secrets remain backend-only in `.env`; the distributed file leaves the Gemini key blank.

## Product boundary

ATLAS is educational. It teaches users how to understand evidence and research public companies. It does not execute trades, manage real money, or provide personalized buy/sell recommendations.

## Sensible future extensions (not implemented in Milestone 5)

- authenticated learner profiles and durable database storage
- scheduled SEC/market-data ingestion and data-quality monitoring
- portfolio simulation using point-in-time historical data
- DeepEval-based online LLM/RAG evaluations and CI quality gates
- production deployment/observability

