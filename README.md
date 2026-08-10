# ATLAS — Your Adaptive Stock Handbook

ATLAS is an evidence-first adaptive stock-market learning platform designed for a person who knows nothing beyond the words “stock market.” It teaches from first principles, checks understanding, and will progressively connect learning to trusted-source company research, thesis building, historical simulation and paper practice.

## Milestone 7 — Data & Research Intelligence

Milestone 7 turns ATLAS's primary-source research into an explainable analysis layer while fixing conversational UX:

- everyday conversation such as “Hi”, “How are you?”, and “Thanks” is handled naturally instead of being falsely rejected as out of scope;
- product identity stays ATLAS, personal/off-topic requests remain redirected, and buy/sell recommendations remain blocked;
- SEC Company Facts are validated for completeness and reporting-period consistency before ATLAS summarizes them;
- ATLAS derives beginner-readable net margin, liabilities-to-assets, cash-to-liabilities, and operating-cash-flow-to-revenue ratios from filing evidence;
- the Official Company Research screen now connects raw financial facts with those derived ratios and explains what each ratio means;
- a comparison API (`/api/compare?left=AAPL&right=MSFT`) normalizes the same evidence fields for two companies without declaring a winner or producing an investment signal;
- the distributed `.env` keeps `ATLAS_GEMINI_API_KEY=` blank and remains configured for `gemini-3.5-flash`.

The API is versioned as `0.7.0`.

## Milestone 6 — Intelligence Engine

Milestone 6 gives ATLAS a dedicated intelligence layer while preserving the clean beginner experience:

- Ask ATLAS now routes questions into product identity, market learning, company learning, company research, investment-decision safety, or out-of-scope categories before generation;
- the RAG fallback uses normalized term vectors plus cosine-similarity retrieval over the curated knowledge base instead of relying only on hard-coded keyword ordering;
- the current Ask ATLAS session supplies recent conversation turns to Gemini so follow-up questions can retain context, while closing the panel still starts a completely fresh session;
- learner level and current lesson remain part of the AI context, allowing explanations to adapt to what the learner is currently doing;
- the Bayesian knowledge-tracing model remains the transparent personalization baseline and recommends prerequisite-ready or weak topics from the learner's device-local profile;
- provider identity stays hidden behind ATLAS: product-identity responses remain deterministic, unrelated personal chat is rejected, and buy/sell recommendations remain blocked;
- cited retrieval remains the fallback whenever Gemini is unconfigured or unavailable, so the learning experience does not silently fabricate current company facts.

The API is versioned as `0.6.0`.

## Milestone 5 — Guided Research & Quality

Milestone 5 turns ATLAS from a working prototype into a richer beginner-learning product:

- every concept now includes four layers: a plain-English definition, **why it matters**, a concrete **real-world picture**, and a short **remember this** takeaway before the knowledge check;
- the lesson remains screen-based rather than becoming a long article or college-course page;
- Ask ATLAS suggestions now change with context: lesson questions while learning, chart/business questions while exploring a stock, and evidence questions while researching a company;
- the former “SEC Research Desk” is presented as **Official Company Research** and explains what the SEC is before showing any financial numbers;
- each SEC-backed financial card explains what the metric means and gives the beginner a question to ask about it;
- the research checklist now teaches a sequence: sales → profit → cash → financial position → original-source verification;
- a provider-independent **Ask ATLAS quality evaluation suite** checks common beginner questions, company-source grounding and safety routing even when an external LLM is unavailable;
- the API is versioned as `0.5.0`, and the existing adaptive learning, retrieval, Gemini enhancement, primary-source company research, safety and fresh-chat behavior remain intact.

### What “SEC” means in ATLAS

SEC stands for the **U.S. Securities and Exchange Commission**. Public U.S. companies submit regulatory reports such as 10-K and 10-Q filings to the SEC. ATLAS uses the SEC's Company Facts/XBRL data to make selected reported values easier for a beginner to read, while preserving the primary-source link and reporting dates. The numbers are evidence to investigate—not predictions or investment recommendations.

## Milestone 4 — Research Intelligence

Milestone 4 turns the six-item foundation into a real beginner journey and connects learning to primary financial evidence:

- a complete interactive learning path spanning Foundations, Read a Business, Value & Markets, and Research & Portfolio;
- only the current six-part module is shown while learning, so the interface stays calm and screen-based;
- the full course remains visible from My Learning with no locked chapters and no distracting attempt/try counters;
- Ask ATLAS now treats “Who are you?” as a valid product question and answers as ATLAS, without exposing a creator name or presenting Gemini as the product;
- unrelated personal chat remains outside scope while stock, market, finance, valuation, portfolio and research questions remain supported;
- a new **SEC Research Desk** retrieves structured Company Facts for the six starter companies from the SEC XBRL API;
- SEC facts are normalized into beginner-readable revenue, net income, assets, liabilities, cash and operating-cash-flow cards with filing dates and primary-source links;
- the live stock chart can now lead directly into company evidence and back into the lesson on reading filings;
- `backend/.env` is already included with a blank `ATLAS_GEMINI_API_KEY=` field—paste your key there; no file renaming is required;
- the ATLAS wordmark and “Your Adaptive Stock Handbook” tagline are larger and easier to read.

The SEC Company Facts API is a primary-source data pipeline: ATLAS ingests JSON XBRL facts, selects filing-backed values, normalizes them to a stable response schema, and preserves the source URL and reporting dates. This is intentionally educational research—not a valuation signal or investment recommendation.

## Milestone 3 foundation

Milestone 3 turns ATLAS from a fixed learning experience into an adaptive one:

- six interactive foundation concepts with a separate understanding check for each;
- an interpretable Bayesian knowledge-tracing model that updates concept mastery after every answer;
- confidence-aware mastery states (`new`, `learning`, `comfortable`, `mastered`);
- prerequisite-aware next-topic recommendations;
- weak-topic detection and automatic reinforcement recommendations;
- a visual learner profile and adaptive learning path with no artificially locked content;
- device-local progress persistence so a learner can continue where they stopped;
- learner-level and current-concept context supplied to Ask ATLAS for more appropriate explanations;
- deterministic ATLAS product identity that does not expose creator information or confuse the underlying Gemini model with the ATLAS product;
- regression tests for the adaptive endpoints and creator identity behavior.

This approach intentionally uses interpretable knowledge tracing rather than training a classifier on fabricated learner data. Later, real interaction history can be used to benchmark learned personalization models against this transparent baseline.

## Milestone 2 foundation

This package contains the trusted-data and retrieval-grounded second milestone:

- screen-based Next.js experience with no long scrolling course page;
- interactive “What is a stock?” learning activity;
- market explorer with searchable stock tickers;
- live/delayed one-month stock prices and charts when the public feed is available;
- clearly identified local demo fallback when the public feed is unavailable;
- beginner-friendly company explanations for major stocks;
- Ask ATLAS connected to FastAPI with lightweight retrieval over curated sources;
- cited beginner answers with clickable SEC, Investor.gov, FINRA, and company evidence;
- company research profiles for six starter stocks, grounded in investor-relations and SEC sources;
- explicit refusal of buy/sell recommendations and a local guidance fallback when the API is offline;
- deterministic mastery baseline that can later be compared with ML personalization;
- FastAPI endpoints for curriculum, trusted-source policy and mastery evaluation;
- curated trust registry (SEC, Investor.gov, FINRA and primary company IR sources);
- backend tests;
- full architecture roadmap.

The retrieval layer remains available as a transparent fallback. When Gemini is configured, Ask ATLAS uses the retrieved ATLAS evidence as context for a beginner-friendly AI explanation while preserving citations and safety rules.

### Enable flexible LLM answers

Ask ATLAS works without a key using its tested retrieval fallback. Milestone 4 already contains `backend/.env`; paste your Gemini Developer API key after `ATLAS_GEMINI_API_KEY=`. The package is configured for `gemini-3.5-flash`. Gemini free-tier eligibility and rate limits are controlled by Google and may change. Keep the key in the backend only and never publish your filled-in `.env`.

The backend resolves `backend/.env` from the application location, so the key is loaded correctly even if Uvicorn is started from a parent directory. Ask ATLAS also configures Gemini 3.5 Flash for low thinking with enough output room for a complete beginner-friendly answer. If the provider ever reports an output-token cutoff, ATLAS rejects the partial answer and transparently falls back to verified retrieval material instead of displaying truncated AI text.

The API response includes `response_mode` (`gemini`, `retrieval`, or `safety`) plus an optional `service_notice`, so the application can distinguish a Gemini answer from a retrieval fallback instead of silently masking an unavailable model.

## Run on Windows (PowerShell)

### 1. Backend

Open PowerShell in the extracted `ATLAS_Milestone_7` folder:

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Check:

`http://127.0.0.1:8000/health`

API documentation:

`http://127.0.0.1:8000/docs`

### 2. Frontend

Open a second PowerShell window in `ATLAS_Milestone_7`:

```powershell
cd frontend
npm install
npm run dev
```

Open:

`http://localhost:3000`

## Run tests

With the backend virtual environment active:

```powershell
cd backend
python -m pytest -q
```

Frontend production check:

```powershell
cd frontend
npm run build
```

## Product rule

ATLAS does not tell users what stock to buy. It teaches users how to understand evidence, research companies, challenge assumptions, practice decisions and reflect on their reasoning.
