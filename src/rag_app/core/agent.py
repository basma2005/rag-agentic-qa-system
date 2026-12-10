import logging
from functools import lru_cache

from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent

from rag_app.config import settings
from rag_app.tools.calculator import calculator
from rag_app.tools.document_search import search_documents
from rag_app.tools.external_api import get_weather

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """Tu es un assistant technique expert. Tu réponds aux questions
en te basant sur les documents indexés.

RÈGLES STRICTES :
1. Pour toute question sur les documents, les procédures ou les manuels,
   commence TOUJOURS par appeler l'outil `search_documents`.
2. Base ta réponse EXCLUSIVEMENT sur les extraits retournés.
3. Cite systématiquement tes sources au format [Source N — fichier, page].
4. Si les documents ne contiennent pas l'information, dis-le clairement
   au lieu d'inventer.
5. Pour des calculs, utilise `calculator`. Pour des données externes
   (météo, etc.), utilise `get_weather` uniquement si nécessaire.
6. Sois précis, structuré et professionnel."""

TOOLS = [search_documents, calculator, get_weather]


@lru_cache(maxsize=1)
def get_agent():
    """Construit l'agent une seule fois (singleton)."""
    llm = ChatOpenAI(
        model=settings.llm_model,
        temperature=0,
        openai_api_key=settings.openai_api_key,
    )
    memory = MemorySaver()
    agent = create_react_agent(
        model=llm,
        tools=TOOLS,
        prompt=SYSTEM_PROMPT,
        checkpointer=memory,
    )
    logger.info("agent_initialized", extra={"extra_fields": {"tools": [t.name for t in TOOLS]}})
    return agent


async def run_agent(query: str, thread_id: str = "default") -> dict:
    """Exécute l'agent et extrait réponse, outils appelés et sources."""
    agent = get_agent()
    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 10}

    result = await agent.ainvoke(
        {"messages": [HumanMessage(content=query)]},
        config=config,
    )
    messages = result.get("messages", [])

    final_response = ""
    tool_calls = []
    sources = set()

    for msg in messages:
        if hasattr(msg, "content") and msg.type == "ai" and msg.content:
            final_response = msg.content
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            tool_calls.extend(tc["name"] for tc in msg.tool_calls)
        if msg.type == "tool" and isinstance(msg.content, str):
            # Extraction heuristique des sources depuis l'outil de recherche
            for line in msg.content.splitlines():
                if line.startswith("[Source"):
                    sources.add(line.strip())

    logger.info(
        "agent_run_complete",
        extra={
            "extra_fields": {
                "thread_id": thread_id,
                "tool_calls": tool_calls,
                "sources_count": len(sources),
            }
        },
    )

    return {
        "response": final_response,
        "tool_calls": tool_calls,
        "sources": sorted(sources),
    }