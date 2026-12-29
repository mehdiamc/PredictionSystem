"""
Persistance optionnelle des prédictions (PostgreSQL) et compteur de visites (Redis).

Fonctionne avec repli automatique : si DB_HOST ou REDIS_HOST ne sont pas définis
(lancement local simple ou tests unitaires sans Docker), les fonctions renvoient
simplement None / [] / False sans jamais bloquer l'application Streamlit.
"""

from __future__ import annotations

import logging
import os
from typing import Any

logger = logging.getLogger(__name__)

try:
    import psycopg
except ImportError:  # pragma: no cover - dépendance optionnelle
    psycopg = None  # type: ignore[assignment]

try:
    import redis
except ImportError:  # pragma: no cover - dépendance optionnelle
    redis = None  # type: ignore[assignment]


def is_db_configured() -> bool:
    """Vérifie si PostgreSQL est configuré via les variables d'environnement."""
    return bool(
        psycopg is not None
        and os.getenv("DB_HOST")
        and os.getenv("POSTGRES_DB")
        and os.getenv("POSTGRES_USER")
        and os.getenv("POSTGRES_PASSWORD")
    )


def is_redis_configured() -> bool:
    """Vérifie si Redis est configuré via les variables d'environnement."""
    return bool(redis is not None and os.getenv("REDIS_HOST"))


def _get_db_connection():
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=2,
    )


def _get_redis_client():
    return redis.Redis(
        host=os.environ["REDIS_HOST"],
        port=int(os.getenv("REDIS_PORT", "6379")),
        socket_connect_timeout=1,
        socket_timeout=1,
        decode_responses=True,
    )


def ensure_schema() -> bool:
    """Crée la table predictions si elle n'existe pas encore (idempotent)."""
    if not is_db_configured():
        return False
    try:
        with _get_db_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS predictions (
                    id SERIAL PRIMARY KEY,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    scenario VARCHAR(16) NOT NULL,
                    model_name VARCHAR(64) NOT NULL,
                    predicted_label VARCHAR(64) NOT NULL,
                    prob_faible NUMERIC(5, 4) NOT NULL,
                    prob_moyen NUMERIC(5, 4) NOT NULL,
                    prob_eleve NUMERIC(5, 4) NOT NULL,
                    inference_ms NUMERIC(8, 2) NOT NULL
                )
                """
            )
            conn.commit()
        return True
    except Exception as exc:  # pragma: no cover - dépend du réseau Docker
        logger.warning("PostgreSQL indisponible (ensure_schema) : %s", exc)
        return False


def increment_visit_counter(key: str = "edupredict:visits") -> int | None:
    """Incrémente et retourne le compteur de visites dans Redis."""
    if not is_redis_configured():
        return None
    try:
        client = _get_redis_client()
        return int(client.incr(key))
    except Exception as exc:
        logger.warning("Redis indisponible (increment_visit_counter) : %s", exc)
        return None


def get_visit_counter(key: str = "edupredict:visits") -> int | None:
    """Lit la valeur courante du compteur Redis sans l'incrémenter."""
    if not is_redis_configured():
        return None
    try:
        client = _get_redis_client()
        value = client.get(key)
        return int(value) if value is not None else 0
    except Exception as exc:
        logger.warning("Redis indisponible (get_visit_counter) : %s", exc)
        return None


def record_prediction(result: dict[str, Any]) -> bool:
    """Enregistre le résultat d'une prédiction dans PostgreSQL."""
    if not is_db_configured():
        return False
    probs = result.get("probabilities", {})
    class_info = result.get("class_info", {})
    try:
        if not ensure_schema():
            return False
        with _get_db_connection() as conn:
            conn.execute(
                """
                INSERT INTO predictions (
                    scenario, model_name, predicted_label,
                    prob_faible, prob_moyen, prob_eleve, inference_ms
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    str(result.get("scenario", "early")),
                    str(result.get("model_name", "unknown")),
                    str(class_info.get("label", "unknown")),
                    float(probs.get("Faible (< 10/20)", 0.0)),
                    float(probs.get("Moyen (10 à 13/20)", 0.0)),
                    float(probs.get("Élevé (≥ 14/20)", 0.0)),
                    float(result.get("inference_time_ms", 0.0)),
                ),
            )
            conn.commit()
        return True
    except Exception as exc:
        logger.warning("PostgreSQL indisponible (record_prediction) : %s", exc)
        return False


def get_recent_predictions(limit: int = 5) -> list[dict[str, Any]]:
    """Retourne les dernières prédictions enregistrées en base."""
    if not is_db_configured():
        return []
    try:
        if not ensure_schema():
            return []
        with _get_db_connection() as conn:
            rows = conn.execute(
                """
                SELECT created_at, scenario, model_name, predicted_label,
                       prob_faible, prob_moyen, prob_eleve, inference_ms
                FROM predictions
                ORDER BY id DESC
                LIMIT %s
                """,
                (int(limit),),
            ).fetchall()
        return [
            {
                "date": r[0].strftime("%Y-%m-%d %H:%M") if r[0] else "",
                "scenario": r[1],
                "modele": r[2],
                "classe": r[3],
                "p_faible": float(r[4]),
                "p_moyen": float(r[5]),
                "p_eleve": float(r[6]),
                "ms": float(r[7]),
            }
            for r in rows
        ]
    except Exception as exc:
        logger.warning("PostgreSQL indisponible (get_recent_predictions) : %s", exc)
        return []
