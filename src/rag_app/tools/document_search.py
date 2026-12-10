from langchain_core.tools import tool

from rag_app.core.retriever import get_retriever


@tool
def search_documents(query: str) -> str:
    """Recherche dans la base de connaissances techniques indexée.
    Utilise cet outil EN PRIORITÉ pour toute question portant sur les
    documents, manuels ou procédures internes. Retourne les extraits
    pertinents avec leurs sources pour citation."""
    results = get_retriever().search(query)
    if not results:
        return "Aucun document pertinent trouvé dans la base de connaissances."
    formatted = [
        f"[Source {r['rank']} — {r['source']}, page {r['page']}]\n{r['content']}"
        for r in results
    ]
    return "\n\n---\n\n".join(formatted)