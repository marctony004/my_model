"""Ranking heuristics for CitySense."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Literal

from .nlp import Preferences
from .retrieval import Candidate

Tier = Literal["Highly Recommended", "Consider", "Not Recommended"]


@dataclass
class Recommendation:
    candidate: Candidate
    tier: Tier
    reason: str
    score: float

    def as_dict(self) -> Dict[str, str | float]:
        return {
            "name": self.candidate.name,
            "neighborhood": self.candidate.neighborhood,
            "category": self.candidate.category,
            "vibe": self.candidate.vibe,
            "cost": self.candidate.cost,
            "tags": self.candidate.tags,
            "description": self.candidate.description,
            "tier": self.tier,
            "score": round(self.score, 3),
            "reason": self.reason,
        }


class Ranker:
    """Score candidates with lightweight heuristics."""

    def score(self, candidate: Candidate, preferences: Preferences) -> float:
        score = candidate.similarity

        if preferences.budget and preferences.budget == candidate.cost:
            score += 0.05

        if preferences.neighborhoods:
            if candidate.neighborhood.lower() in preferences.neighborhoods:
                score += 0.15

        if preferences.vibe:
            if candidate.vibe.lower() in preferences.vibe:
                score += 0.1
            if any(tag in preferences.vibe for tag in candidate.tags.split(";")):
                score += 0.05

        if preferences.interests:
            if any(interest in candidate.tags for interest in preferences.interests):
                score += 0.1

        return score

    def label(self, score: float) -> Tier:
        if score >= 0.35:
            return "Highly Recommended"
        if score >= 0.2:
            return "Consider"
        return "Not Recommended"

    def rank(self, candidates: Iterable[Candidate], preferences: Preferences) -> List[Recommendation]:
        scored: List[Recommendation] = []
        for candidate in candidates:
            score = self.score(candidate, preferences)
            tier = self.label(score)
            reason = self._build_reason(candidate, tier, preferences)
            scored.append(Recommendation(candidate=candidate, tier=tier, reason=reason, score=score))

        scored.sort(key=lambda rec: rec.score, reverse=True)
        return scored

    def _build_reason(self, candidate: Candidate, tier: Tier, preferences: Preferences) -> str:
        highlights: List[str] = []

        if preferences.neighborhoods and candidate.neighborhood.lower() in preferences.neighborhoods:
            highlights.append("matches your neighborhood")
        if preferences.vibe and candidate.vibe.lower() in preferences.vibe:
            highlights.append("fits the vibe you asked for")
        if preferences.interests and any(interest in candidate.tags for interest in preferences.interests):
            highlights.append("covers your requested activity")
        if preferences.budget and candidate.cost == preferences.budget:
            highlights.append("within your budget signal")

        base_reason = candidate.description or "Locally loved option."
        if highlights:
            base_reason = f"{base_reason} ({'; '.join(highlights)})"

        if tier == "Highly Recommended":
            return f"Top pick: {base_reason}"
        if tier == "Consider":
            return f"Solid option: {base_reason}"
        return f"Lower fit: {base_reason}"


__all__ = ["Ranker", "Recommendation", "Tier"]
