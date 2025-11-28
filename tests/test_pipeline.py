from citysense.pipeline import CitySensePipeline


def test_plan_itinerary_returns_ranked_results():
    pipeline = CitySensePipeline()
    itinerary = pipeline.plan_itinerary(
        "Going to Miami this weekend. Nightlife Saturday and brunch Sunday near South Beach.",
        extra_interests=["rooftop"],
    )

    tiers = {rec.tier for rec in itinerary.recommendations}
    assert "Highly Recommended" in tiers
    assert itinerary.recommendations, "Expected at least one recommendation"
