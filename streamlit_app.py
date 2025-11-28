"""Streamlit chat-style demo for CitySense."""

from __future__ import annotations

import streamlit as st

from citysense.pipeline import CitySensePipeline

st.set_page_config(page_title="CitySense", page_icon="🌴")
pipeline = CitySensePipeline()

st.title("🏙️ CitySense: Miami")
st.write("Enter a short prompt and get a ranked, labeled itinerary in seconds.")

with st.form("plan_form"):
    prompt = st.text_area("Travel prompt", "Going to Miami this weekend. Nightlife Saturday and brunch Sunday near South Beach.")
    extra_interests = st.text_input("Optional extra interests (comma separated)", "")
    submitted = st.form_submit_button("Plan my day")

if submitted:
    interests = [item.strip() for item in extra_interests.split(",") if item.strip()]
    itinerary = pipeline.plan_itinerary(prompt, extra_interests=interests)

    st.subheader(f"Itinerary for {itinerary.city}")
    st.caption("Ranked by how well each place fits your prompt.")

    for rec in itinerary.recommendations:
        color = "green" if rec.tier == "Highly Recommended" else "orange" if rec.tier == "Consider" else "red"
        st.markdown(f"**{rec.candidate.name}** — {rec.tier}")
        st.write(f"_{rec.reason}_")
        meta = [
            f"Neighborhood: {rec.candidate.neighborhood}",
            f"Category: {rec.candidate.category}",
            f"Vibe: {rec.candidate.vibe}",
            f"Cost: {rec.candidate.cost}",
            f"Tags: {rec.candidate.tags}",
        ]
        st.caption(" | ".join(meta))
        st.divider()
