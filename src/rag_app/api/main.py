import json
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage

from rag_app.api.schemas import QueryRequest, QueryResponse
from rag_app.config import settings
from rag_app.core.agent import get_agent, run_agent
from rag_app.core.ingestion import build_vectorstore, load_documents
from rag_app.logging_config import setup_logging

setup_logging(settings.log_level)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("api_starting", extra={"extra_fields": {"environment": settings.environment}})
    yield
    logger.info("api_stopping")


app = FastAPI(
    title="RAG Agentic API",
    version="1.0.0",
    description="Système de Question-Réponse Agentique sur documents techniques.",
    lifespan=lifespan,
)


@app.get("/health")
async def health():
    return {"status": "ok", "environment": settings.environment}


@app.post("/ask", response_model=QueryResponse)
async def ask(request: QueryRequest):
    try:
        result = await run_agent(request.query, thread_id=request.thread_id)
        return QueryResponse(
            answer=result["response"],
            sources=result["sources"],
            tools_used=result["tool_calls"],
            thread_id=request.thread_id,
        )
    except Exception:
        logger.exception("ask_failed", extra={"extra_fields": {"query_preview": request.query[:80]}})
        raise HTTPException(status_code=500, detail="Erreur interne lors du traitement de la requête.")


@app.post("/ask/stream")
async def ask_stream(request: QueryRequest):
    """Streaming SSE réel via astream_events (émet les tokens à la volée)."""

    async def event_generator():
        try:
            agent = get_agent()
            config = {
                "configurable": {"thread_id": request.thread_id},
                "recursion_limit": 10,
            }
            async for event in agent.astream_events(
                {"messages": [HumanMessage(content=request.query)]},
                config=config,
                version="v2",
            ):
                if event["event"] == "on_chat_model_stream":
                    content = event["data"]["chunk"].content
                    if content:
                        yield f"data: {json.dumps({'token': content})}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            logger.exception("stream_failed")
            yield f"data: {json.dumps({'error': str(e)})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Seuls les PDF sont acceptés.")
    path = f"{settings.data_dir}/{file.filename}"
    with open(path, "wb") as f:
        f.write(await file.read())

    try:
        docs = load_documents(settings.data_dir)
        build_vectorstore(docs)
    except Exception:
        logger.exception("upload_failed")
        raise HTTPException(status_code=500, detail="Échec de l'indexation du fichier.")

    return {"message": "Fichier indexé avec succès.", "filename": file.filename}