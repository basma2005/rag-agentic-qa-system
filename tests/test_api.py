"""Tests de l'API FastAPI (health + endpoint /ask)."""
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from rag_app.api.main import app

client = TestClient(app)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@patch("rag_app.api.main.run_agent", new_callable=AsyncMock)
def test_ask(mock_run):
    mock_run.return_value = {
        "response": "Réponse de test [Source 1 — doc.pdf, page 2].",
        "tool_calls": ["search_documents"],
        "sources": ["[Source 1 — doc.pdf, page 2]"],
        "thread_id": "default",
    }
    resp = client.post("/ask", json={"query": "Question test"})
    assert resp.status_code == 200
    body = resp.json()
    assert "Réponse de test" in body["answer"]
    assert body["tools_used"] == ["search_documents"]
    assert body["sources"] == ["[Source 1 — doc.pdf, page 2]"]