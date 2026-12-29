-- Initialisation automatique de la base EduPredict AI (exécuté au 1er démarrage)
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
);
