# 🏙️ CitySense: An NLP-Powered Conversational Travel Planner

CitySense is a conversational chatbot project that transforms a short user prompt into a curated, ranked itinerary. It combines light-weight intent extraction, retrieval-augmented generation, and ranking on a small set of Miami venues to demonstrate the core ideas behind the travel-planning workflow described in the project brief.

## 📌 Problem Statement

Travelers waste hours sifting through unstructured information and biased reviews when planning city experiences. **Goal:** provide a fast, conversational system that produces curated, context-aware recommendations based on a user’s preferences (city, vibe, budget, date/time).

## 👥 Stakeholder Map

| Stakeholder | Role / Interest | Goals / Needs |
|--------------|----------------|---------------|
| **End Users (Travelers)** | Use chatbot for personalized itineraries | Quick, accurate, trustworthy suggestions |
| **Hospitality Businesses** | Appear in ranked recommendations | Visibility + foot traffic |
| **Developers / Consultants (Team)** | Design + evaluate CitySense | Demonstrate NLP + GenAI solution |
| **Data Providers** | Supply POI / review data | Ensure accuracy + freshness |
| **Instructor / Evaluator** | Assess methodology | Verify real-world NLP impact |

## 🎯 S.M.A.R.T Goals

| **Criterion** | **Goal Description** |
|----------------|----------------------|
| **Specific** | Build an NLP chatbot that produces a 5-10 item ranked itinerary for a chosen city (starting with Miami). |
| **Measurable** | 1️⃣ ≥ 80 % user task-success rate   2️⃣ ≥ 70 % retrieval relevance (NDCG@5)  3️⃣ Response time < 6 s. |
| **Achievable** | Uses GPT API + FastAPI + Streamlit + curated Miami POI dataset; feasible within one semester. |
| **Relevant** | Aligns with NLP course outcomes (entity recognition, RAG, ranking) and travel industry needs. |
| **Time-Bound** | MVP delivered in 4 weeks  • User testing by Week 5  • Final demo by project due date. |

## 🧩 NLP Domain & Scope

| Area | Description |
|-------|--------------|
| **Conversational AI / Chatbots** | Natural-language dialog for city discovery. |
| **Information Retrieval + RAG** | Fetch venues + reviews from structured data. |
| **Entity Recognition & Intent Parsing** | Detect city, date/time, vibe, budget. |
| **Recommendation / Ranking** | Label venues (Highly Recommended → Not Recommended). |
| **Summarization / Sentiment** | Explain *why* each venue is recommended. |

## 🛠 Tools & Technologies

| Category | Tools |
|-----------|-------|
| **LLM / NLP** | OpenAI GPT API, spaCy, NLTK |
| **Backend** | FastAPI / Flask |
| **Frontend** | Streamlit (chat UI) |
| **Data Store** | CSV or SQLite (POIs) → optional Chroma vector DB |
| **Testing / Eval** | pytest, pandas, Jupyter Notebooks |
| **Project Mgmt** | GitHub Classroom, Microsoft Planner |

## 📦 Project structure

```
.
├── README.md                # This file
├── requirements.txt         # Python dependencies for API + Streamlit demo
├── citysense
│   ├── api.py               # FastAPI app exposing the itinerary endpoint
│   ├── nlp.py               # Lightweight intent + entity parsing helpers
│   ├── pipeline.py          # Orchestrates parsing, retrieval, and ranking
│   ├── ranking.py           # Heuristics to label venues by quality tier
│   ├── retrieval.py         # Simple TF–IDF retrieval over the POI dataset
│   └── data
│       └── miami_pois.csv   # Sample POI dataset
├── streamlit_app.py         # Minimal Streamlit chat-style UI
└── tests
    └── test_pipeline.py     # Smoke test for the pipeline
```

## 🚀 Getting started

### 1) Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2) Run the FastAPI backend

```bash
uvicorn citysense.api:app --reload --port 8000
```

Send a request:

```bash
curl -X POST http://localhost:8000/plan \
  -H "Content-Type: application/json" \
  -d '{"message": "Going to Miami this weekend. Nightlife Saturday and brunch Sunday near South Beach"}'
```

### 3) Try the Streamlit chat demo

```bash
streamlit run streamlit_app.py
```

Enter a travel prompt (e.g., “I want rooftop bars Saturday night and a calm brunch on Sunday near South Beach”) to see ranked suggestions.

## 🧠 How it works

1. **Intent + entity parsing**: `citysense.nlp.extract_preferences` detects the city, date/time hints (daypart), vibe keywords, budgets, and neighborhoods mentioned in a prompt.
2. **Retrieval**: `citysense.retrieval.POIRetriever` builds a TF–IDF index over the sample Miami POI dataset and returns the closest venues for the parsed preferences.
3. **Ranking + labeling**: `citysense.ranking.Ranker` adds heuristic boosts for vibe and neighborhood alignment, then labels each venue as **Highly Recommended**, **Consider**, or **Not Recommended**.
4. **Frontend/Backend**: `citysense.api` exposes the pipeline via FastAPI, while `streamlit_app.py` shows a minimal chat UI that runs the same pipeline locally.

## 🧪 Testing

```bash
pytest
```

This runs a smoke test that verifies the pipeline returns at least one recommendation per tier for a typical Miami weekend prompt.

## 🔮 Next steps

- Plug in a live LLM for richer intent parsing and justification text.
- Expand the dataset beyond Miami and add vector search (e.g., Chroma) for multi-city retrieval.
- Add user profiles and A/B testing hooks to measure quality metrics like NDCG@5 and task success.
