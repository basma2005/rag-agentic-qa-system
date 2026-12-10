"""CLI d'indexation : charge data/ et construit l'index FAISS."""
import argparse
import sys
from pathlib import Path

# --- AJOUTEZ CES LIGNES (force Python à lire le dossier src) ---
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
# ---------------------------------------------------------------

from rag_app.config import settings
from rag_app.core.ingestion import build_vectorstore, load_documents
from rag_app.logging_config import setup_logging


def main() -> int:
    parser = argparse.ArgumentParser(description="Construit l'index FAISS des documents.")
    parser.add_argument("--data-dir", default=settings.data_dir, help="Répertoire des documents")
    args = parser.parse_args()

    setup_logging(settings.log_level)

    print(f"[1/2] Chargement depuis {args.data_dir}…")
    docs = load_documents(args.data_dir)
    if not docs:
        print(f"❌ Aucun document trouvé dans {args.data_dir}", file=sys.stderr)
        return 1
    print(f"      {len(docs)} page(s) chargée(s)")

    print(f"[2/2] Génération des embeddings et index FAISS…")
    build_vectorstore(docs)
    print(f"✅ Index sauvegardé dans {settings.faiss_index_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())