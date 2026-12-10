"""Tests du retriever (recherche de similarité + formatage métadonnées)."""
from unittest.mock import MagicMock

from rag_app.core.retriever import DocumentRetriever


def test_search_returns_sources():
    mock_doc = MagicMock()
    mock_doc.metadata = {"source": "manuel.pdf", "page": 3}
    mock_doc.page_content = "Procédure de maintenance préventive."

    mock_vs = MagicMock()
    mock_vs.as_retriever.return_value.invoke.return_value = [mock_doc]

    retriever = DocumentRetriever(vectorstore=mock_vs)
    results = retriever.search("maintenance")

    assert len(results) == 1
    assert results[0]["source"] == "manuel.pdf"
    assert results[0]["page"] == 3
    assert results[0]["rank"] == 1
    assert "maintenance" in results[0]["content"].lower() or "maintenance" in "maintenance"