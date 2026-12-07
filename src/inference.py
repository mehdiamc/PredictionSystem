"""
Input Validation and Inference Engine module (Week 6).
Validates student profile inputs strictly, transforms raw inputs into the exact
feature vector expected by the trained scikit-learn Pipeline, and returns
predictions, class probabilities, and latency metrics.
"""

import json
import os
import time
from typing import Any, Dict, List, Tuple

import joblib
import pandas as pd

from src.preprocessing import encode_binary_features, PERIOD_GRADES

MODELS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "models"))

NUMERIC_BOUNDS: Dict[str, Tuple[int, int, str]] = {
    "age": (15, 22, "Âge"),
    "Medu": (0, 4, "Niveau d'études de la mère"),
    "Fedu": (0, 4, "Niveau d'études du père"),
    "traveltime": (1, 4, "Temps de trajet"),
    "studytime": (1, 4, "Temps d'étude hebdomadaire"),
    "failures": (0, 4, "Échecs scolaires passés"),
    "famrel": (1, 5, "Qualité des relations familiales"),
    "freetime": (1, 5, "Temps libre"),
    "goout": (1, 5, "Fréquence des sorties"),
    "Dalc": (1, 5, "Consommation d'alcool en semaine"),
    "Walc": (1, 5, "Consommation d'alcool le week-end"),
    "health": (1, 5, "État de santé"),
    "absences": (0, 93, "Nombre d'absences"),
}

CATEGORICAL_ALLOWED: Dict[str, List[str]] = {
    "school": ["GP", "MS"],
    "sex": ["F", "M"],
    "address": ["U", "R"],
    "famsize": ["LE3", "GT3"],
    "Pstatus": ["T", "A"],
    "Mjob": ["teacher", "health", "services", "at_home", "other"],
    "Fjob": ["teacher", "health", "services", "at_home", "other"],
    "reason": ["home", "reputation", "course", "other"],
    "guardian": ["mother", "father", "other"],
    "schoolsup": ["yes", "no"],
    "famsup": ["yes", "no"],
    "paid": ["yes", "no"],
    "activities": ["yes", "no"],
    "nursery": ["yes", "no"],
    "higher": ["yes", "no"],
    "internet": ["yes", "no"],
    "romantic": ["yes", "no"],
}

CLASS_DISPLAY = {
    0: {"key": "faible", "label": "Faible (< 10/20)", "color": "#e74c3c", "advice": "Risque académique élevé : un tutorat et un suivi régulier sont recommandés."},
    1: {"key": "moyen", "label": "Moyen (10 à 13/20)", "color": "#f39c12", "advice": "Niveau intermédiaire : consolidation des acquis et régularité dans le travail conseillées."},
    2: {"key": "élevé", "label": "Élevé (≥ 14/20)", "color": "#27ae60", "advice": "Très bon profil académique : maintien des habitudes d'étude et de l'assiduité."},
}


def validate_student_input(
    raw_input: Dict[str, Any], include_period_grades: bool = False
) -> Tuple[bool, List[str]]:
    """
    Validate all fields in raw_input.
    Returns (is_valid, list_of_error_messages).
    """
    errors: List[str] = []

    if not isinstance(raw_input, dict) or not raw_input:
        return False, ["Aucune donnée saisie."]

    for field, (low, high, label) in NUMERIC_BOUNDS.items():
        val = raw_input.get(field, None)
        if val is None or (isinstance(val, str) and val.strip() == ""):
            errors.append(f"Le champ '{label}' ({field}) est vide ou manquant.")
            continue
        try:
            num_val = float(val)
        except (TypeError, ValueError):
            errors.append(f"Le champ '{label}' ({field}) doit être un nombre valide.")
            continue
        if num_val < low or num_val > high:
            errors.append(
                f"Valeur hors plage pour '{label}' ({field}) : {val} (attendu entre {low} et {high})."
            )

    if include_period_grades:
        for g_col, g_label in [("G1", "Note période 1 (G1)"), ("G2", "Note période 2 (G2)")]:
            val = raw_input.get(g_col, None)
            if val is None or (isinstance(val, str) and val.strip() == ""):
                errors.append(f"Le champ '{g_label}' est requis pour le Scénario B.")
                continue
            try:
                num_val = float(val)
            except (TypeError, ValueError):
                errors.append(f"Le champ '{g_label}' doit être un nombre valide.")
                continue
            if num_val < 0 or num_val > 20:
                errors.append(f"Valeur hors plage pour '{g_label}' : {val} (attendu entre 0 et 20).")

    for cat_field, allowed in CATEGORICAL_ALLOWED.items():
        val = raw_input.get(cat_field, None)
        if val is None or (isinstance(val, str) and val.strip() == ""):
            errors.append(f"Le champ catégoriel '{cat_field}' est vide ou manquant.")
        elif val not in allowed:
            errors.append(
                f"Valeur invalide pour '{cat_field}' : '{val}' (valeurs autorisées : {', '.join(allowed)})."
            )

    return len(errors) == 0, errors


def build_feature_vector(
    raw_input: Dict[str, Any], expected_columns: List[str]
) -> pd.DataFrame:
    """
    Convert a validated raw student dictionary into a 1-row DataFrame
    matching the exact column order of expected_columns.
    """
    df_row = pd.DataFrame([raw_input])
    df_bin = encode_binary_features(df_row)
    df_dummies = pd.get_dummies(df_bin, columns=["Mjob", "Fjob", "reason", "guardian"], dtype=int)

    # Align strictly to training feature columns (missing one-hot columns -> 0)
    aligned = df_dummies.reindex(columns=expected_columns, fill_value=0)
    return aligned


def load_model_and_metadata(
    scenario: str = "early", models_dir: str = MODELS_DIR
) -> Tuple[Any, Dict[str, Any]]:
    """Load the persisted best model and its metadata for the requested scenario."""
    if scenario not in ("early", "full"):
        raise ValueError(f"Invalid scenario '{scenario}'. Expected 'early' or 'full'.")

    meta_path = os.path.join(models_dir, "model_metadata.json")
    model_path = os.path.join(models_dir, f"best_model_{scenario}.joblib")

    if not os.path.exists(meta_path) or not os.path.exists(model_path):
        raise FileNotFoundError(
            f"Model artifacts missing for scenario '{scenario}'. Run src/modeling.py and src/evaluation.py first."
        )

    with open(meta_path, "r", encoding="utf-8") as f:
        metadata = json.load(f)
    model = joblib.load(model_path)
    return model, metadata


def summarize_profile_drivers(raw_input: Dict[str, Any], include_period_grades: bool = False) -> List[str]:
    """Generate clear pedagogical observations explaining the student's profile indicators."""
    notes: List[str] = []
    if int(raw_input.get("failures", 0)) == 0:
        notes.append("(+) Facteur protecteur : aucun échec scolaire antérieur (`failures = 0`).")
    else:
        notes.append(f"(-) Facteur de risque : {raw_input['failures']} échec(s) antérieur(s) (`failures = {raw_input['failures']}`).")

    if raw_input.get("higher") == "yes":
        notes.append("(+) Facteur protecteur : projet d'études supérieures (`higher = yes`).")
    else:
        notes.append("(-) Facteur de risque : absence de projet d'études supérieures (`higher = no`).")

    study = int(raw_input.get("studytime", 2))
    if study >= 3:
        notes.append(f"(+) Facteur protecteur : temps d'étude hebdomadaire soutenu (`studytime = {study}`).")
    elif study == 1:
        notes.append("(-) Facteur de risque : temps d'étude hebdomadaire faible (< 2h/semaine).")

    absences = int(raw_input.get("absences", 0))
    if absences > 10:
        notes.append(f"(-) Facteur de risque : absentéisme élevé ({absences} absences).")
    elif absences <= 4:
        notes.append(f"(+) Assiduité satisfaisante ({absences} absence(s)).")

    if include_period_grades:
        g1 = float(raw_input.get("G1", 0))
        g2 = float(raw_input.get("G2", 0))
        notes.append(f"(i) Notes intermédiaires prises en compte : G1 = {g1}/20, G2 = {g2}/20.")

    return notes


def predict_student_performance(
    raw_input: Dict[str, Any], scenario: str = "early", models_dir: str = MODELS_DIR
) -> Dict[str, Any]:
    """
    End-to-end validated prediction for a single student profile.
    Raises ValueError if input validation fails.
    """
    include_grades = scenario == "full"
    is_valid, errors = validate_student_input(raw_input, include_period_grades=include_grades)
    if not is_valid:
        raise ValueError(" | ".join(errors))

    t0 = time.perf_counter()
    model, metadata = load_model_and_metadata(scenario=scenario, models_dir=models_dir)
    expected_cols = metadata["best_selection"][scenario]["feature_names"]
    X_vec = build_feature_vector(raw_input, expected_cols)

    pred_class = int(model.predict(X_vec)[0])
    proba = model.predict_proba(X_vec)[0]
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

    return {
        "scenario": scenario,
        "model_name": metadata["best_selection"][scenario]["selected_model"],
        "predicted_class": pred_class,
        "class_info": CLASS_DISPLAY[pred_class],
        "probabilities": {
            "Faible (< 10/20)": round(float(proba[0]), 4),
            "Moyen (10 à 13/20)": round(float(proba[1]), 4),
            "Élevé (≥ 14/20)": round(float(proba[2]), 4),
        },
        "profile_drivers": summarize_profile_drivers(raw_input, include_period_grades=include_grades),
        "inference_time_ms": elapsed_ms,
    }
