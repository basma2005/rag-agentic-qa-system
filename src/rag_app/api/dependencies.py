"""Injection de dépendances FastAPI — utilise le singleton de core.retriever."""

from rag_app.core.retriever import DocumentRetriever, get_retriever

__all__ = ["get_retriever", "DocumentRetriever"]