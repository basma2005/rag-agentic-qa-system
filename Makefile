.PHONY: help install install-dev run-api run-ui index test lint format docker-build docker-up

help:
	@echo "Commandes disponibles :"
	@echo "  make install     : installer les dépendances de production"
	@echo "  make install-dev : installer + dev (tests)"
	@echo "  make run-api     : lancer l'API FastAPI"
	@echo "  make run-ui      : lancer Streamlit"
	@echo "  make index       : construire l'index FAISS"
	@echo "  make test        : exécuter les tests"
	@echo "  make lint        : vérifier le code (ruff + mypy)"
	@echo "  make format      : formater le code (ruff)"
	@echo "  make docker-up   : démarrer docker-compose"

install:
	pip install -e .

install-dev:
	pip install -e ".[dev]"

run-api:
	uvicorn rag_app.api.main:app --reload --host 0.0.0.0 --port 8000

run-ui:
	streamlit run streamlit_app.py --server.port 8501

index:
	python scripts/build_index.py

test:
	pytest tests/ -v --cov=rag_app --cov-report=term-missing

lint:
	ruff check src/ tests/ scripts/
	mypy src/

format:
	ruff format src/ tests/ scripts/
	ruff check --fix src/ tests/ scripts/

docker-build:
	docker compose build

docker-up:
	docker compose up