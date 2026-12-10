# RAG Agentic System

Système de Question-Réponse Agentique sur documents techniques avec citations de sources et couche tool use (APIs externes, calculs).

## Stack

- **Python 3.10+**
- **LangChain / LangGraph** — orchestration RAG et agent ReAct
- **OpenAI** — GPT-4o-mini (LLM) + text-embedding-3-small (embeddings)
- **FAISS** — base vectorielle persistante
- **FastAPI** — API REST (+ SSE streaming)
- **Streamlit** — interface de démonstration

## Architecture

```
PDF/TXT → [ingestion] → chunks → embeddings → FAISS
                                                   │
Question utilisateur ─────────────────────────────┤
                                                   ▼
                              Agent ReAct (LLM + tools)
                                ├─ search_documents (RAG)
                                ├─ calculator (AST sécurisé)
                                └─ get_weather (API externe)
                                                   │
                                                   ▼
                              Réponse + citations + traçabilité
```

## Démarrage rapide

```bash
# 1. Environnement
python3.11 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,ui]"

# 2. Configuration
cp .env.example .env
# Éditer .env : renseigner OPENAI_API_KEY

# 3. Placer un PDF dans data/

# 4. Indexer
python scripts/build_index.py

# 5. Lancer l'API
uvicorn rag_app.api.main:app --reload

# 6. Lancer l'UI (autre terminal)
streamlit run streamlit_app.py
```

## Endpoints

| Méthode | URL | Description |
|---|---|---|
| `GET` | `/health` | Healthcheck |
| `POST` | `/ask` | Question → réponse + sources |
| `POST` | `/ask/stream` | Réponse en streaming (SSE) |
| `POST` | `/upload` | Upload PDF et réindexation |
| `GET` | `/docs` | Documentation OpenAPI interactive |

## Tests

```bash
pytest tests/ -v --cov=rag_app
```

## Évaluation

```bash
python scripts/evaluate.py   # RAGAS : faithfulness, answer_relevancy, context_precision
```

## Docker

```bash
docker compose up --build
# API   → http://localhost:8000
# UI    → http://localhost:8501
```