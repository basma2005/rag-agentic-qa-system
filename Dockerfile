FROM python:3.11-slim

WORKDIR /app

# Dépendances système (libmagic pour python-magic/unstructured)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libmagic1 \
    && rm -rf /var/lib/apt/lists/*

# Copier le manifeste + le code source AVANT pip install .
COPY pyproject.toml README.md ./
COPY src/ ./src/

# Installer les dépendances + le package (cache Docker optimisé)
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir .

# Copier le reste (scripts, streamlit_app, data en volume)
COPY scripts/ ./scripts/
COPY streamlit_app.py ./

EXPOSE 8000

CMD ["uvicorn", "rag_app.api.main:app", "--host", "0.0.0.0", "--port", "8000"]