"""Tests unitaires du module optionnel de persistance (PostgreSQL + Redis)."""

from unittest.mock import MagicMock, patch

from src import history_store

SAMPLE_RESULT = {
    "scenario": "early",
    "model_name": "LogisticRegression",
    "class_info": {"label": "Moyen (10 à 13/20)"},
    "probabilities": {
        "Faible (< 10/20)": 0.25,
        "Moyen (10 à 13/20)": 0.55,
        "Élevé (≥ 14/20)": 0.20,
    },
    "inference_time_ms": 12.4,
}


def test_fallback_when_env_vars_missing(monkeypatch):
    for var in ("DB_HOST", "POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD", "REDIS_HOST"):
        monkeypatch.delenv(var, raising=False)

    assert history_store.is_db_configured() is False
    assert history_store.is_redis_configured() is False
    assert history_store.ensure_schema() is False
    assert history_store.record_prediction(SAMPLE_RESULT) is False
    assert history_store.get_recent_predictions() == []
    assert history_store.increment_visit_counter() is None
    assert history_store.get_visit_counter() is None


def test_redis_counter_with_mock(monkeypatch):
    monkeypatch.setenv("REDIS_HOST", "cache")
    fake_client = MagicMock()
    fake_client.incr.return_value = 42
    fake_client.get.return_value = "42"

    fake_redis_mod = MagicMock()
    fake_redis_mod.Redis.return_value = fake_client

    with patch.object(history_store, "redis", fake_redis_mod):
        assert history_store.is_redis_configured() is True
        assert history_store.increment_visit_counter() == 42
        assert history_store.get_visit_counter() == 42


def test_redis_failure_falls_back_gracefully(monkeypatch):
    monkeypatch.setenv("REDIS_HOST", "cache")
    fake_redis_mod = MagicMock()
    fake_redis_mod.Redis.side_effect = ConnectionError("redis down")

    with patch.object(history_store, "redis", fake_redis_mod):
        assert history_store.increment_visit_counter() is None
        assert history_store.get_visit_counter() is None


def test_postgres_record_and_read_with_mock(monkeypatch):
    monkeypatch.setenv("DB_HOST", "db")
    monkeypatch.setenv("POSTGRES_DB", "edupredict")
    monkeypatch.setenv("POSTGRES_USER", "edupredict")
    monkeypatch.setenv("POSTGRES_PASSWORD", "secret")

    fake_conn = MagicMock()
    fake_conn.__enter__.return_value = fake_conn
    fake_conn.__exit__.return_value = False
    fake_conn.execute.return_value.fetchall.return_value = []

    fake_psycopg = MagicMock()
    fake_psycopg.connect.return_value = fake_conn

    with patch.object(history_store, "psycopg", fake_psycopg):
        assert history_store.is_db_configured() is True
        assert history_store.record_prediction(SAMPLE_RESULT) is True
        assert history_store.get_recent_predictions(limit=5) == []
