"""Configuration pytest. Chargé par pytest avant les fichiers de test."""
import os

# DÉFINIR AVANT TOUT IMPORT de rag_app.*
os.environ.setdefault("OPENAI_API_KEY", "sk-test-dummy-key-for-ci")
os.environ.setdefault("LLM_MODEL", "gpt-4o-mini")
os.environ.setdefault("EMBEDDING_MODEL", "text-embedding-3-small")
os.environ.setdefault("LOG_LEVEL", "WARNING")
os.environ.setdefault("ENVIRONMENT", "test")