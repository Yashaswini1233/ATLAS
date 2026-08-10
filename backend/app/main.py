from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .adaptive import evaluate_mastery, recommend_learning, update_knowledge
from .curriculum import CURRICULUM
from .models import (
    AskRequest,
    AskResponse,
    CompanyResearch,
    KnowledgeUpdateRequest,
    KnowledgeUpdateResult,
    LearnerProfileRequest,
    LearningRecommendation,
    MasteryResult,
    QuizAttempt,
    ResearchSnapshot,
    ResearchIntelligence,
    CompanyComparison,
)
from .llm import enhance_with_llm
from .rag import answer_question, company_research
from .research import fetch_research_snapshot
from .research_intelligence import build_research_intelligence, compare_snapshots
from .trusted_sources import TRUSTED_SOURCES

app = FastAPI(
    title="ATLAS API",
    version="0.7.0",
    description="Backend for ATLAS — Your Adaptive Stock Handbook",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "product": "ATLAS"}


@app.get("/api/curriculum")
def curriculum() -> list[dict]:
    return CURRICULUM


@app.get("/api/trusted-sources")
def trusted_sources():
    return TRUSTED_SOURCES


@app.post("/api/mastery/evaluate", response_model=MasteryResult)
def mastery(attempt: QuizAttempt) -> MasteryResult:
    return evaluate_mastery(attempt)


@app.post("/api/ask", response_model=AskResponse)
async def ask_atlas(request: AskRequest) -> AskResponse:
    baseline = answer_question(request.question, request.symbol)
    return await enhance_with_llm(
        request.question,
        request.symbol,
        baseline,
        learner_level=request.learner_level,
        current_concept=request.current_concept,
        history=request.history,
    )


@app.post("/api/adaptive/update", response_model=KnowledgeUpdateResult)
def adaptive_update(attempt: KnowledgeUpdateRequest) -> KnowledgeUpdateResult:
    return update_knowledge(attempt)


@app.post("/api/adaptive/recommend", response_model=LearningRecommendation)
def adaptive_recommend(profile: LearnerProfileRequest) -> LearningRecommendation:
    return recommend_learning(profile)


@app.get("/api/company/{symbol}", response_model=CompanyResearch)
def company(symbol: str) -> CompanyResearch:
    result = company_research(symbol)
    if result is None:
        raise HTTPException(status_code=404, detail="Company profile not available")
    return result


@app.get("/api/research/{symbol}", response_model=ResearchSnapshot)
async def research(symbol: str) -> ResearchSnapshot:
    return await fetch_research_snapshot(symbol)


@app.get("/api/research/{symbol}/intelligence", response_model=ResearchIntelligence)
async def research_intelligence(symbol: str) -> ResearchIntelligence:
    snapshot = await fetch_research_snapshot(symbol)
    return build_research_intelligence(snapshot)


@app.get("/api/compare", response_model=CompanyComparison)
async def compare_companies(left: str, right: str) -> CompanyComparison:
    left_snapshot = await fetch_research_snapshot(left)
    right_snapshot = await fetch_research_snapshot(right)
    return compare_snapshots(left_snapshot, right_snapshot)
