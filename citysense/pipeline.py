"""CitySense pipeline orchestration."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Sequence

from .nlp import Preferences, extract_preferences
from .ranking import Ranker, Recommendation
from .retrieval import POIRetriever


@dataclass
class Itinerary:
    city: str
    preferences: Preferences
    recommendations: List[Recommendation]

    def as_dict(self) -> dict:
        return {
            "city": self.city,
            "preferences": {
                "city": self.preferences.city,
                "neighborhoods": sorted(self.preferences.neighborhoods),
                "vibe": sorted(self.preferences.vibe),
                "interests": sorted(self.preferences.interests),
                "budget": self.preferences.budget,
                "dayparts": sorted(self.preferences.dayparts),
            },
            "recommendations": [rec.as_dict() for rec in self.recommendations],
        }


class CitySensePipeline:
    """Tie together parsing, retrieval, and ranking."""

    def __init__(self, data_path: Path | str | None = None) -> None:
        dataset_path = data_path or Path(__file__).parent / "data" / "miami_pois.csv"
        self.retriever = POIRetriever(dataset_path)
        self.ranker = Ranker()

    def plan_itinerary(
        self,
        prompt: str,
        city: str = "Miami",
        extra_interests: Optional[Sequence[str]] = None,
        budget: Optional[str] = None,
        top_k: int = 9,
    ) -> Itinerary:
        preferences = extract_preferences(prompt, default_city=city, extra_interests=extra_interests)
        if budget:
            preferences.budget = budget
        candidates = self.retriever.search(preferences, top_k=top_k)
        recommendations = self.ranker.rank(candidates, preferences)
        return Itinerary(city=preferences.city, preferences=preferences, recommendations=recommendations)


__all__ = ["CitySensePipeline", "Itinerary"]
