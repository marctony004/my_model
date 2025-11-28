"""Lightweight intent extraction for CitySense.

This module uses keyword and regex-based heuristics to keep dependencies light
while still capturing the most common cues in a travel prompt (city, vibe,
budget, neighborhoods, and daypart).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional, Sequence, Set

DAYPARTS = {
    "morning": {"morning", "breakfast", "sunrise"},
    "afternoon": {"afternoon", "lunch", "midday"},
    "evening": {"evening", "dinner", "sunset"},
    "night": {"night", "late-night", "late night", "club", "nightlife"},
    "weekend": {"weekend", "saturday", "sunday"},
}

VIBE_KEYWORDS = {
    "high-energy": {"dj", "dance", "club", "nightlife", "party", "loud"},
    "relaxed": {"calm", "relaxed", "chill", "spa", "quiet"},
    "brunch": {"brunch", "daytime", "mimosa", "breakfast"},
    "rooftop": {"rooftop", "view", "skyline"},
    "romantic": {"date", "romantic", "couple"},
}

BUDGET_KEYWORDS = {
    "$": {"cheap", "budget", "$", "inexpensive"},
    "$$": {"moderate", "$$", "casual"},
    "$$$": {"$$$", "pricey", "expensive"},
    "$$$$": {"$$$$", "luxury", "high-end"},
}

NEIGHBORHOODS = {
    "south beach",
    "miami beach",
    "wynwood",
    "brickell",
    "little havana",
    "design district",
    "mid-beach",
    "edgewater",
    "miami river",
    "mimo district",
    "little river",
}


@dataclass
class Preferences:
    """Parsed preferences from a user prompt."""

    city: str = "Miami"
    neighborhoods: Set[str] = field(default_factory=set)
    vibe: Set[str] = field(default_factory=set)
    interests: Set[str] = field(default_factory=set)
    budget: Optional[str] = None
    dayparts: Set[str] = field(default_factory=set)

    def extend(self, additional: Sequence[str]) -> None:
        for item in additional:
            cleaned = item.strip().lower()
            if cleaned:
                self.interests.add(cleaned)


CITY_PATTERN = re.compile(r"\b(?P<city>[A-Z][a-z]+(?: [A-Z][a-z]+)*)\b")


def normalize_budget(text: str) -> Optional[str]:
    for symbol, keywords in BUDGET_KEYWORDS.items():
        for keyword in keywords:
            if keyword.lower() in text:
                return symbol
    return None


def detect_neighborhoods(text: str) -> Set[str]:
    lowered = text.lower()
    hits = {n for n in NEIGHBORHOODS if n in lowered}
    return hits


def detect_dayparts(text: str) -> Set[str]:
    lowered = text.lower()
    detected: Set[str] = set()
    for label, keywords in DAYPARTS.items():
        if any(word in lowered for word in keywords):
            detected.add(label)
    return detected


def detect_vibes(text: str) -> Set[str]:
    lowered = text.lower()
    vibes: Set[str] = set()
    for label, keywords in VIBE_KEYWORDS.items():
        if any(word in lowered for word in keywords):
            vibes.add(label)
    return vibes


def extract_preferences(text: str, default_city: str = "Miami", extra_interests: Optional[Sequence[str]] = None) -> Preferences:
    """Parse a prompt into structured preferences.

    The function is intentionally deterministic and light-weight so it can run in
    constrained environments while still driving meaningful retrieval/ranking.
    """

    preferences = Preferences(city=default_city)
    lowered = text.lower()

    if match := CITY_PATTERN.search(text):
        preferences.city = match.group("city")

    preferences.budget = normalize_budget(lowered)
    preferences.neighborhoods = detect_neighborhoods(lowered)
    preferences.dayparts = detect_dayparts(lowered)
    preferences.vibe = detect_vibes(lowered)

    intents: Set[str] = set()
    if "brunch" in lowered:
        intents.add("brunch")
    if any(word in lowered for word in ("nightlife", "night", "club", "dance")):
        intents.add("nightlife")
    if "bar" in lowered:
        intents.add("bar")
    if "beach" in lowered:
        intents.add("beach")
    if "spa" in lowered:
        intents.add("spa")

    preferences.interests = intents

    if extra_interests:
        preferences.extend(extra_interests)

    return preferences


__all__ = [
    "Preferences",
    "extract_preferences",
    "detect_dayparts",
    "detect_neighborhoods",
    "detect_vibes",
    "normalize_budget",
]
