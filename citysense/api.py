"""FastAPI server exposing the CitySense itinerary endpoint."""

from __future__ import annotations

from typing import List, Optional

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .pipeline import CitySensePipeline

app = FastAPI(title="CitySense Travel Planner", version="0.1.0")
pipeline = CitySensePipeline()


class PlanRequest(BaseModel):
    message: str = Field(..., description="User travel prompt")
    city: str = Field("Miami", description="City to plan for")
    preferences: Optional[List[str]] = Field(None, description="Additional interests to bias the search")
    budget: Optional[str] = Field(None, description="Budget hint such as $, $$, $$$, $$$$")


class PlanResponse(BaseModel):
    city: str
    preferences: dict
    recommendations: List[dict]


@app.get("/")
def root() -> dict:
    return {
        "name": "CitySense",
        "description": "Conversational travel planner demo",
        "docs": "/docs",
    }


@app.post("/plan", response_model=PlanResponse)
def plan(request: PlanRequest) -> PlanResponse:
    itinerary = pipeline.plan_itinerary(
        request.message,
        city=request.city,
        extra_interests=request.preferences,
        budget=request.budget,
    )

    payload = itinerary.as_dict()
    return PlanResponse(**payload)


__all__ = ["app"]
