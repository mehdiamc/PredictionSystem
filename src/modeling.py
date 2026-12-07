"""
Model Training, Cross-Validation, and Hyperparameter Tuning module (Week 4).
Trains and tunes multiple supervised classification pipelines (Logistic Regression,
Random Forest, Gradient Boosting) using Stratified 5-Fold Cross-Validation
for both Scenario A (Early Detection without G1/G2) and Scenario B (Full Features with G1/G2).
"""

import json
import os
import time
from typing import Dict, Any, Tuple, List

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

RANDOM_STATE = 42
MODELS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "models"))
PROCESSED_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "processed"))


def load_split_data(
    subject: str = "mat", scenario: str = "early", processed_dir: str = PROCESSED_DIR
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """Load pre-split stratified train and test datasets for a given subject and scenario."""
    train_path = os.path.join(processed_dir, f"train_{subject}_{scenario}.csv")
    test_path = os.path.join(processed_dir, f"test_{subject}_{scenario}.csv")

    if not os.path.exists(train_path) or not os.path.exists(test_path):
        raise FileNotFoundError(
            f"Split files not found: {train_path} / {test_path}. Run src/preprocessing.py first."
        )

    df_train = pd.read_csv(train_path)
    df_test = pd.read_csv(test_path)

    X_train = df_train.drop(columns=["target"])
    y_train = df_train["target"]
    X_test = df_test.drop(columns=["target"])
    y_test = df_test["target"]
    return X_train, X_test, y_train, y_test


def get_model_search_spaces() -> Dict[str, Dict[str, Any]]:
    """Define model pipelines and hyperparameter grids for GridSearchCV."""
    return {
        "LogisticRegression": {
            "pipeline": Pipeline([
                ("scaler", StandardScaler()),
                ("clf", LogisticRegression(max_iter=2000, random_state=RANDOM_STATE)),
            ]),
            "param_grid": {
                "clf__C": [0.05, 0.1, 0.5, 1.0, 5.0],
                "clf__class_weight": [None, "balanced"],
            },
        },
        "RandomForest": {
            "pipeline": Pipeline([
                ("scaler", StandardScaler()),
                ("clf", RandomForestClassifier(random_state=RANDOM_STATE)),
            ]),
            "param_grid": {
                "clf__n_estimators": [100, 200],
                "clf__max_depth": [4, 6, 8, None],
                "clf__min_samples_leaf": [1, 2, 4],
                "clf__class_weight": [None, "balanced"],
            },
        },
        "GradientBoosting": {
            "pipeline": Pipeline([
                ("scaler", StandardScaler()),
                ("clf", GradientBoostingClassifier(random_state=RANDOM_STATE)),
            ]),
            "param_grid": {
                "clf__n_estimators": [50, 100, 150],
                "clf__learning_rate": [0.05, 0.1],
                "clf__max_depth": [2, 3],
            },
        },
    }


def train_and_tune_scenario(
    subject: str = "mat",
    scenario: str = "early",
    n_splits: int = 5,
    scoring: str = "f1_macro",
    models_dir: str = MODELS_DIR,
) -> Dict[str, Any]:
    """
    Run Stratified K-Fold GridSearchCV for all candidate models on a given scenario.
    Saves tuned model pipelines as .joblib files and returns CV summary metadata.
    """
    os.makedirs(models_dir, exist_ok=True)
    X_train, X_test, y_train, y_test = load_split_data(subject=subject, scenario=scenario)

    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=RANDOM_STATE)
    spaces = get_model_search_spaces()

    scenario_results: Dict[str, Any] = {
        "subject": subject,
        "scenario": scenario,
        "n_train": int(len(X_train)),
        "n_test": int(len(X_test)),
        "n_features": int(X_train.shape[1]),
        "feature_names": list(X_train.columns),
        "models": {},
    }

    for model_name, spec in spaces.items():
        t0 = time.perf_counter()
        grid = GridSearchCV(
            estimator=spec["pipeline"],
            param_grid=spec["param_grid"],
            cv=cv,
            scoring=scoring,
            n_jobs=-1,
            refit=True,
        )
        grid.fit(X_train, y_train)
        elapsed = round(time.perf_counter() - t0, 3)

        model_filename = f"{model_name.lower()}_{subject}_{scenario}.joblib"
        model_path = os.path.join(models_dir, model_filename)
        joblib.dump(grid.best_estimator_, model_path)

        scenario_results["models"][model_name] = {
            "best_params": grid.best_params_,
            "cv_best_f1_macro": round(float(grid.best_score_), 4),
            "cv_std_f1_macro": round(
                float(grid.cv_results_["std_test_score"][grid.best_index_]), 4
            ),
            "training_time_sec": elapsed,
            "model_path": model_path,
        }
        print(
            f"[{subject}/{scenario}] {model_name:18s} | CV F1-macro = {grid.best_score_:.4f} "
            f"| time = {elapsed:.2f}s | params = {grid.best_params_}"
        )

    return scenario_results


def train_all_scenarios(
    subject: str = "mat", models_dir: str = MODELS_DIR
) -> Dict[str, Any]:
    """Train both Early (no G1/G2) and Full (with G1/G2) scenarios and persist metadata."""
    os.makedirs(models_dir, exist_ok=True)
    all_results = {
        "early": train_and_tune_scenario(subject=subject, scenario="early", models_dir=models_dir),
        "full": train_and_tune_scenario(subject=subject, scenario="full", models_dir=models_dir),
    }

    summary_path = os.path.join(models_dir, f"training_summary_{subject}.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    print(f"\n[OK] Saved training summary to: {summary_path}")
    return all_results


if __name__ == "__main__":
    train_all_scenarios(subject="mat")
