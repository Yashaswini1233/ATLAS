from typing import Literal

from pydantic import BaseModel, Field


class QuizAttempt(BaseModel):
    concept_id: str
    correct: bool
    confidence: int = Field(ge=1, le=5)
    attempts: int = Field(default=1, ge=1)


class MasteryResult(BaseModel):
    concept_id: str
    mastery_score: float
    state: Literal["learning", "ready", "mastered"]
    recommendation: str


class TrustedSource(BaseModel):
    name: str
    domain: str
    purpose: str
    authority: Literal["primary", "regulatory", "institutional"]


class ConversationTurn(BaseModel):
    role: Literal["user", "atlas"]
    text: str = Field(min_length=1, max_length=1200)


class AskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=500)
    symbol: str | None = Field(default=None, max_length=10)
    learner_level: str | None = Field(default=None, max_length=40)
    current_concept: str | None = Field(default=None, max_length=60)
    history: list[ConversationTurn] = Field(default_factory=list, max_length=8)


class Citation(BaseModel):
    title: str
    source: str
    url: str


class AskResponse(BaseModel):
    answer: str
    citations: list[Citation]
    grounded: bool = True
    response_mode: Literal["gemini", "retrieval", "safety"] = "retrieval"
    service_notice: str | None = None
    safety_note: str = "Educational information only — not investment advice."
    intent: str | None = None


class CompanyResearch(BaseModel):
    symbol: str
    name: str
    overview: str
    earns: str
    watch: str
    citations: list[Citation]


class ResearchMetric(BaseModel):
    key: str
    label: str
    value: float | None = None
    unit: str = "USD"
    period: str | None = None
    filed: str | None = None


class ResearchSnapshot(BaseModel):
    symbol: str
    company_name: str
    available: bool
    source: str = "SEC EDGAR Company Facts API"
    source_url: str
    fetched_at: str
    metrics: list[ResearchMetric] = Field(default_factory=list)
    notice: str | None = None


class DerivedMetric(BaseModel):
    key: str
    label: str
    value: float | None = None
    unit: str = "%"
    explanation: str


class ResearchQuality(BaseModel):
    completeness_percent: int
    status: Literal["ready", "partial"]
    warnings: list[str] = Field(default_factory=list)


class ResearchIntelligence(BaseModel):
    symbol: str
    company_name: str
    derived_metrics: list[DerivedMetric]
    quality: ResearchQuality
    primary_source_url: str


class ComparisonMetric(BaseModel):
    key: str
    label: str
    left_value: float | None = None
    right_value: float | None = None
    unit: str = "USD"


class CompanyComparison(BaseModel):
    left_symbol: str
    right_symbol: str
    metrics: list[ComparisonMetric]
    notice: str = "Compare evidence, not just stock prices. Reporting periods can differ."


class KnowledgeUpdateRequest(BaseModel):
    concept_id: str = Field(min_length=1, max_length=60)
    correct: bool
    confidence: int = Field(default=3, ge=1, le=5)
    previous_mastery: float = Field(default=0.2, ge=0, le=1)
    attempts: int = Field(default=1, ge=1)


class KnowledgeUpdateResult(BaseModel):
    concept_id: str
    mastery_probability: float
    state: Literal["new", "learning", "comfortable", "mastered"]
    delta: float
    recommendation: str


class LearnerProfileRequest(BaseModel):
    mastery: dict[str, float] = Field(default_factory=dict)
    attempts: dict[str, int] = Field(default_factory=dict)


class LearningRecommendation(BaseModel):
    next_concept_id: str | None
    next_concept_title: str | None
    reason: str
    weak_topics: list[str]
    ready_concepts: list[str]
    mastered_count: int
    total_concepts: int
    overall_mastery: float
