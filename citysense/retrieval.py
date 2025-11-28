"""Retrieval utilities for CitySense."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

from .nlp import Preferences


@dataclass
class Candidate:
    name: str
    neighborhood: str
    category: str
    vibe: str
    cost: str
    tags: str
    description: str
    similarity: float


class POIRetriever:
    """Simple TF–IDF retriever over a CSV of points of interest."""

    def __init__(self, data_path: Path | str) -> None:
        path = Path(data_path)
        if not path.exists():
            raise FileNotFoundError(f"Dataset not found: {path}")

        self.data = pd.read_csv(path)
        self.data.fillna("", inplace=True)

        corpus = self.data.apply(self._row_to_text, axis=1).tolist()
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.index = self.vectorizer.fit_transform(corpus)

    def _row_to_text(self, row: pd.Series) -> str:
        parts = [
            row.get("name", ""),
            row.get("neighborhood", ""),
            row.get("category", ""),
            row.get("vibe", ""),
            row.get("tags", ""),
            row.get("description", ""),
        ]
        return " ".join(str(part) for part in parts)

    def _build_query(self, preferences: Preferences) -> str:
        tokens: List[str] = [preferences.city]
        tokens.extend(preferences.interests)
        tokens.extend(preferences.vibe)
        tokens.extend(preferences.neighborhoods)
        if preferences.budget:
            tokens.append(preferences.budget)
        tokens.extend(preferences.dayparts)
        return " ".join(tokens)

    def search(self, preferences: Preferences, top_k: int = 12) -> List[Candidate]:
        query = self._build_query(preferences)
        query_vec = self.vectorizer.transform([query])
        similarity_scores = linear_kernel(query_vec, self.index).flatten()

        top_indices = similarity_scores.argsort()[::-1][:top_k]
        candidates: List[Candidate] = []

        for idx in top_indices:
            row = self.data.iloc[idx]
            candidate = Candidate(
                name=row["name"],
                neighborhood=row["neighborhood"],
                category=row["category"],
                vibe=row["vibe"],
                cost=row["cost"],
                tags=row["tags"],
                description=row["description"],
                similarity=float(similarity_scores[idx]),
            )
            candidates.append(candidate)
        return candidates


__all__ = ["POIRetriever", "Candidate"]
