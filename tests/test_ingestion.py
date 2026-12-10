"""Tests du pipeline d'ingestion (chargement + persistance FAISS)."""
from unittest.mock import MagicMock, patch

from langchain_core.documents import Document


def test_load_documents_pdf_txt(tmp_path):
    txt = tmp_path / "test.txt"
    txt.write_text("Contenu de test.", encoding="utf-8")

    from rag_app.core.ingestion import load_documents

    docs = load_documents(str(tmp_path))
    assert len(docs) >= 1
    assert any("Contenu de test" in d.page_content for d in docs)


@patch("rag_app.core.ingestion.OpenAIEmbeddings")
@patch("rag_app.core.ingestion.FAISS")
def test_build_vectorstore_saves(mock_faiss, mock_embeddings, tmp_path, monkeypatch):
    from rag_app.config import settings

    monkeypatch.setattr(settings, "faiss_index_path", str(tmp_path / "faiss"))

    mock_vs = MagicMock()
    mock_faiss.from_documents.return_value = mock_vs

    from rag_app.core.ingestion import build_vectorstore

    docs = [Document(page_content="test", metadata={"source": "t.txt"})]
    result = build_vectorstore(docs)

    mock_vs.save_local.assert_called_once()
    assert result is mock_vs