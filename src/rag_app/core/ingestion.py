import logging
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from rag_app.config import settings

logger = logging.getLogger(__name__)


def load_documents(data_dir: str) -> list:
    """Charge tous les PDF et TXT d'un répertoire."""
    docs = []
    for path in Path(data_dir).glob("**/*"):
        if path.suffix.lower() == ".pdf":
            docs.extend(PyPDFLoader(str(path)).load())
        elif path.suffix.lower() == ".txt":
            docs.extend(TextLoader(str(path), encoding="utf-8").load())
    logger.info("documents_loaded", extra={"extra_fields": {"count": len(docs)}})
    return docs


def build_vectorstore(documents: list) -> FAISS:
    """Découpe, embedde et construit l'index FAISS."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(documents)

    embeddings = OpenAIEmbeddings(
        model=settings.embedding_model,
        openai_api_key=settings.openai_api_key,
    )
    vectorstore = FAISS.from_documents(chunks, embeddings)

    Path(settings.faiss_index_path).parent.mkdir(parents=True, exist_ok=True)
    vectorstore.save_local(settings.faiss_index_path)

    logger.info(
        "vectorstore_built",
        extra={"extra_fields": {"chunks": len(chunks), "index_path": settings.faiss_index_path}},
    )
    return vectorstore


def load_vectorstore() -> FAISS:
    """Recharge un index FAISS existant."""
    embeddings = OpenAIEmbeddings(
        model=settings.embedding_model,
        openai_api_key=settings.openai_api_key,
    )
    return FAISS.load_local(
        settings.faiss_index_path,
        embeddings,
        allow_dangerous_deserialization=True,
    )