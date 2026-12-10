"""Script d'évaluation hors ligne du pipeline RAG avec RAGAS."""
import asyncio

from datasets import Dataset
from ragas import evaluate
from ragas.metrics import answer_relevancy, context_precision, faithfulness

from rag_app.core.agent import run_agent

EVAL_QUESTIONS = [
    {"question": "Quelle est la procédure de maintenance préventive ?", "ground_truth": "..."},
    # Ajoutez 10-20 questions de référence
]


async def build_eval_dataset() -> Dataset:
    rows = {"question": [], "answer": [], "contexts": [], "ground_truth": []}
    for item in EVAL_QUESTIONS:
        result = await run_agent(item["question"])
        rows["question"].append(item["question"])
        rows["answer"].append(result["response"])
        rows["contexts"].append(result["sources"] or ["Aucun contexte"])
        rows["ground_truth"].append(item["ground_truth"])
    return Dataset.from_dict(rows)


if __name__ == "__main__":
    dataset = asyncio.run(build_eval_dataset())
    scores = evaluate(dataset, metrics=[faithfulness, answer_relevancy, context_precision])
    print(scores)
    # Cible : faithfulness > 0.85, answer_relevancy > 0.80