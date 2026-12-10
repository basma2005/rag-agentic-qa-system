import logging
from functools import lru_cache

from langchain_community.vectorstores import FAISS

from rag_app.config import settings
from rag_app.core.ingestion import load_vectorstore

logger = logging.getLogger(__name__)


class DocumentRetriever:
    """Encapsule la recherche de similarité avec métadonnées pour les citations."""

    def __init__(self, vectorstore: FAISS | None = None):
        self._vectorstore = vectorstore or load_vectorstore()
        self._retriever = self._vectorstore.as_retriever(
            search_kwargs={"k": settings.top_k_results}
        )

    def search(self, query: str) -> list[dict]:
        docs = self._retriever.invoke(query)
        results = []
        for i, doc in enumerate(docs):
            results.append(
                {
                    "rank": i + 1,
                    "source": doc.metadata.get("source", "inconnu"),
                    "page": doc.metadata.get("page", "?"),
                    "content": doc.page_content,
                }
            )
        logger.info(
            "retrieval_complete",
            extra={"extra_fields": {"query_preview": query[:80], "chunks_found": len(results)}},
        )
        return results


@lru_cache(maxsize=1)
def get_retriever() -> DocumentRetriever:
    """Singleton unique du retriever — partagé par les outils et l'API."""
    return DocumentRetriever()