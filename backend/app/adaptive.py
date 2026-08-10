from .curriculum import flatten_concepts
from .models import (
    KnowledgeUpdateRequest,
    KnowledgeUpdateResult,
    LearnerProfileRequest,
    LearningRecommendation,
    MasteryResult,
    QuizAttempt,
)


def evaluate_mastery(attempt: QuizAttempt) -> MasteryResult:
    """Small, explainable baseline used before learner-history ML is introduced.

    ATLAS starts with deterministic mastery rules because a new project has no
    learner dataset yet. Later milestones will compare ML knowledge-tracing
    models against this baseline rather than fabricating personalization.
    """
    correctness = 1.0 if attempt.correct else 0.0
    confidence = attempt.confidence / 5
    retry_penalty = min((attempt.attempts - 1) * 0.08, 0.32)
    score = max(0.0, min(1.0, 0.8 * correctness + 0.2 * confidence - retry_penalty))

    if score >= 0.88:
        state = "mastered"
        recommendation = "Continue to the next prerequisite-ready concept."
    elif score >= 0.62:
        state = "ready"
        recommendation = "Try one applied example before moving on."
    else:
        state = "learning"
        recommendation = "Re-explain this concept with a different analogy and retry."

    return MasteryResult(
        concept_id=attempt.concept_id,
        mastery_score=round(score, 3),
        state=state,
        recommendation=recommendation,
    )


def update_knowledge(attempt: KnowledgeUpdateRequest) -> KnowledgeUpdateResult:
    """Update concept mastery with an interpretable Bayesian knowledge-tracing step.

    The model estimates whether the learner already knows the concept, then
    updates that probability from the answer. A small learning transition is
    applied after every attempt so practice itself can improve mastery.
    """
    prior = attempt.previous_mastery
    slip = 0.10
    guess = 0.20

    if attempt.correct:
        evidence_known = prior * (1 - slip)
        evidence_unknown = (1 - prior) * guess
    else:
        evidence_known = prior * slip
        evidence_unknown = (1 - prior) * (1 - guess)

    denominator = evidence_known + evidence_unknown
    posterior = evidence_known / denominator if denominator else prior

    # Confidence is useful evidence, but it must not overpower correctness.
    confidence = attempt.confidence / 5
    if attempt.correct:
        posterior += (confidence - 0.6) * 0.05
    else:
        posterior -= max(0.0, confidence - 0.6) * 0.06

    learn_probability = max(0.06, 0.16 - min(attempt.attempts - 1, 4) * 0.02)
    mastery = posterior + (1 - posterior) * learn_probability
    mastery = round(max(0.02, min(0.99, mastery)), 3)

    if mastery >= 0.85:
        state = "mastered"
        recommendation = "You have strong evidence of mastery. Continue to a prerequisite-ready concept."
    elif mastery >= 0.65:
        state = "comfortable"
        recommendation = "You are comfortable here. Try an applied example, then continue."
    elif mastery >= 0.35:
        state = "learning"
        recommendation = "Keep this concept active. ATLAS will give you another explanation or example."
    else:
        state = "new"
        recommendation = "Stay with the foundation and retry after a simpler explanation."

    return KnowledgeUpdateResult(
        concept_id=attempt.concept_id,
        mastery_probability=mastery,
        state=state,
        delta=round(mastery - prior, 3),
        recommendation=recommendation,
    )


def recommend_learning(profile: LearnerProfileRequest) -> LearningRecommendation:
    concepts = flatten_concepts()
    concept_by_id = {concept["id"]: concept for concept in concepts}
    mastery = {key: max(0.0, min(1.0, value)) for key, value in profile.mastery.items()}

    mastered = [concept["id"] for concept in concepts if mastery.get(concept["id"], 0) >= 0.85]
    weak = [
        concept["id"]
        for concept in concepts
        if profile.attempts.get(concept["id"], 0) > 0 and mastery.get(concept["id"], 0) < 0.55
    ]

    ready = []
    for concept in concepts:
        current = mastery.get(concept["id"], 0)
        prerequisites = concept.get("prerequisites", [])
        prerequisites_ready = all(mastery.get(item, 0) >= 0.60 for item in prerequisites)
        if current < 0.85 and prerequisites_ready:
            ready.append(concept["id"])

    if weak:
        next_id = weak[0]
        reason = "This concept needs reinforcement before ATLAS adds more complexity."
    elif ready:
        next_id = ready[0]
        reason = "Your prerequisite concepts are ready, so this is the clearest next step."
    else:
        next_id = None
        reason = "Review your current concepts to unlock the next prerequisite-ready topic."

    attempted_values = [mastery.get(key, 0) for key, count in profile.attempts.items() if count > 0]
    overall = round(sum(attempted_values) / len(attempted_values), 3) if attempted_values else 0.0

    return LearningRecommendation(
        next_concept_id=next_id,
        next_concept_title=concept_by_id[next_id]["title"] if next_id else None,
        reason=reason,
        weak_topics=weak,
        ready_concepts=ready,
        mastered_count=len(mastered),
        total_concepts=len(concepts),
        overall_mastery=overall,
    )
