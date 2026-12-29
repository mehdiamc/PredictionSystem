# syntax=docker/dockerfile:1

# =====================================================================
# Étape 1 (builder) : installe les dépendances Python dans un venv isolé
# =====================================================================
FROM python:3.11-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /build

# Dépendances copiées AVANT le code pour profiter du cache des couches Docker
COPY requirements.txt .
RUN python -m venv /opt/venv \
    && /opt/venv/bin/pip install --upgrade pip \
    && /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

# =====================================================================
# Étape 2 (runtime) : image d'exécution légère, sans pip cache ni root
# =====================================================================
FROM python:3.11-slim AS runtime

ARG APP_VERSION=1.0.0

LABEL org.opencontainers.image.title="EduPredict AI" \
      org.opencontainers.image.description="Application Streamlit de prédiction des performances académiques (PFA EMSI)" \
      org.opencontainers.image.authors="mehdiamchiche" \
      org.opencontainers.image.version="${APP_VERSION}" \
      org.opencontainers.image.source="https://github.com/mehdiamc/PredictionSystem"

ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_VERSION="${APP_VERSION}"

WORKDIR /app

# Utilisateur non-root pour limiter l'impact en cas de compromission
RUN useradd --create-home --shell /bin/bash appuser

# On récupère uniquement le venv préparé dans l'étape builder
COPY --from=builder /opt/venv /opt/venv

# On copie uniquement les fichiers nécessaires à l'exécution (pas docs/tests/notebooks)
COPY --chown=appuser:appuser app.py ./
COPY --chown=appuser:appuser .streamlit/ ./.streamlit/
COPY --chown=appuser:appuser src/ ./src/
COPY --chown=appuser:appuser models/ ./models/
COPY --chown=appuser:appuser data/processed/ ./data/processed/
COPY --chown=appuser:appuser reports/comparatif_modeles.csv ./reports/comparatif_modeles.csv
COPY --chown=appuser:appuser reports/figures/ ./reports/figures/

USER appuser

# Documentation du port écouté par Streamlit (ne publie rien vers l'hôte)
EXPOSE 8501

HEALTHCHECK --interval=15s --timeout=5s --start-period=20s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health')"]

# Forme exec (tableau JSON) pour recevoir correctement les signaux d'arrêt (SIGTERM)
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]
