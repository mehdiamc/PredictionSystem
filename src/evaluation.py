"""
Model Evaluation, Comparison, Feature Importance, and Selection module (Week 5).
Computes Accuracy, Precision, Recall, F1-Score (macro & weighted), and Confusion Matrices;
generates comparison figures; and persists the selected best models + metadata.
"""

import json
import os
import shutil
from typing import Dict, Any, List, Optional, Tuple

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
)

from src.modeling import load_split_data, MODELS_DIR

CLASS_NAMES = ["Faible (<10)", "Moyen (10-13)", "Élevé (≥14)"]
FIGURES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "reports", "figures"))
REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "reports"))


def evaluate_single_model(
    model: Any, X_test: pd.DataFrame, y_test: pd.Series
) -> Dict[str, Any]:
    """Compute all 5 required classification metrics and confusion matrix on test set."""
    y_pred = model.predict(X_test)
    cm = confusion_matrix(y_test, y_pred, labels=[0, 1, 2])
    report = classification_report(
        y_test, y_pred, labels=[0, 1, 2], target_names=CLASS_NAMES, output_dict=True, zero_division=0
    )

    return {
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "precision_macro": round(float(precision_score(y_test, y_pred, average="macro", zero_division=0)), 4),
        "recall_macro": round(float(recall_score(y_test, y_pred, average="macro", zero_division=0)), 4),
        "f1_macro": round(float(f1_score(y_test, y_pred, average="macro", zero_division=0)), 4),
        "f1_weighted": round(float(f1_score(y_test, y_pred, average="weighted", zero_division=0)), 4),
        "confusion_matrix": cm.tolist(),
        "classification_report": report,
    }


def extract_feature_importance(model_pipeline: Any, feature_names: List[str]) -> pd.DataFrame:
    """
    Extract feature importance from a fitted sklearn Pipeline.
    Uses feature_importances_ for tree ensembles and mean |coef_| across classes for linear models.
    """
    clf = model_pipeline.named_steps["clf"] if hasattr(model_pipeline, "named_steps") else model_pipeline
    if hasattr(clf, "feature_importances_"):
        importances = clf.feature_importances_
    elif hasattr(clf, "coef_"):
        importances = np.mean(np.abs(clf.coef_), axis=0)
    else:
        importances = np.zeros(len(feature_names))

    total = importances.sum()
    norm_imp = importances / total if total > 0 else importances
    df_imp = pd.DataFrame({
        "feature": feature_names,
        "importance": np.round(norm_imp, 4),
    }).sort_values("importance", ascending=False).reset_index(drop=True)
    return df_imp


def evaluate_and_select_models(
    subject: str = "mat",
    models_dir: str = MODELS_DIR,
    reports_dir: str = REPORTS_DIR,
    figures_dir: str = FIGURES_DIR,
) -> Dict[str, Any]:
    """
    Evaluate all trained models for Early and Full scenarios, build comparison tables,
    select the best model per scenario, save best_model_*.joblib + metadata, and plot figures.
    """
    os.makedirs(reports_dir, exist_ok=True)
    os.makedirs(figures_dir, exist_ok=True)

    summary_path = os.path.join(models_dir, f"training_summary_{subject}.json")
    if not os.path.exists(summary_path):
        raise FileNotFoundError(f"Training summary not found at {summary_path}. Run src/modeling.py first.")

    with open(summary_path, "r", encoding="utf-8") as f:
        training_summary = json.load(f)

    comparison_rows = []
    eval_details: Dict[str, Any] = {}
    best_selection: Dict[str, Any] = {}

    for scenario in ["early", "full"]:
        X_train, X_test, y_train, y_test = load_split_data(subject=subject, scenario=scenario)
        scenario_info = training_summary[scenario]
        eval_details[scenario] = {}

        best_model_name = None
        best_score = -1.0
        best_acc = -1.0
        best_model_obj = None

        for model_name, model_meta in scenario_info["models"].items():
            model_obj = joblib.load(model_meta["model_path"])
            metrics = evaluate_single_model(model_obj, X_test, y_test)
            eval_details[scenario][model_name] = metrics

            comparison_rows.append({
                "Scénario": "A — Détection Précoce (Sans G1/G2)" if scenario == "early" else "B — Suivi Semestriel (Avec G1/G2)",
                "scenario_key": scenario,
                "Modèle": model_name,
                "CV F1-Macro": model_meta["cv_best_f1_macro"],
                "Accuracy": metrics["accuracy"],
                "Précision (Macro)": metrics["precision_macro"],
                "Rappel (Macro)": metrics["recall_macro"],
                "F1-Score (Macro)": metrics["f1_macro"],
                "F1-Score (Weighted)": metrics["f1_weighted"],
                "Temps (s)": model_meta["training_time_sec"],
            })

            # Selection criterion: highest Test F1-Macro, tie-break by Accuracy
            if (metrics["f1_macro"], metrics["accuracy"]) > (best_score, best_acc):
                best_score = metrics["f1_macro"]
                best_acc = metrics["accuracy"]
                best_model_name = model_name
                best_model_obj = model_obj

        best_dest = os.path.join(models_dir, f"best_model_{scenario}.joblib")
        shutil.copy2(scenario_info["models"][best_model_name]["model_path"], best_dest)

        df_imp = extract_feature_importance(best_model_obj, list(X_test.columns))
        best_selection[scenario] = {
            "selected_model": best_model_name,
            "model_path": best_dest,
            "metrics": eval_details[scenario][best_model_name],
            "feature_names": list(X_test.columns),
            "top_features": df_imp.head(15).to_dict(orient="records"),
        }

    df_comp = pd.DataFrame(comparison_rows)
    comp_csv_path = os.path.join(reports_dir, "comparatif_modeles.csv")
    df_comp.to_csv(comp_csv_path, index=False)

    metadata = {
        "subject": subject,
        "class_names": CLASS_NAMES,
        "best_selection": best_selection,
        "all_evaluations": eval_details,
    }
    meta_path = os.path.join(models_dir, "model_metadata.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    # Generate evaluation plots
    plot_model_comparison(df_comp, save_path=os.path.join(figures_dir, "06_comparatif_modeles.png"))
    plot_confusion_matrices(eval_details, save_path=os.path.join(figures_dir, "07_matrices_confusion.png"))
    plot_feature_importances(best_selection, save_path=os.path.join(figures_dir, "08_importance_variables.png"))

    return metadata


def plot_model_comparison(df_comp: pd.DataFrame, save_path: Optional[str] = None) -> plt.Figure:
    """Plot bar chart comparing Accuracy, Precision, Recall, and F1-Macro across models and scenarios."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2), sharey=True)
    metrics_cols = ["Accuracy", "Précision (Macro)", "Rappel (Macro)", "F1-Score (Macro)"]

    for ax, (sc_key, title) in zip(
        axes,
        [
            ("early", "Scénario A — Détection Précoce (Sans G1/G2)"),
            ("full", "Scénario B — Suivi Semestriel (Avec G1/G2)"),
        ],
    ):
        sub = df_comp[df_comp["scenario_key"] == sc_key].set_index("Modèle")[metrics_cols]
        sub.plot(kind="bar", ax=ax, edgecolor="black", width=0.72)
        for container in ax.containers:
            ax.bar_label(container, fmt="%.2f", padding=2, fontsize=7.5)
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_ylabel("Score (0 à 1)")
        ax.set_ylim(0, 1.08)
        ax.tick_params(axis="x", rotation=0)
        ax.legend(fontsize=8, loc="upper left")
        ax.grid(axis="y", linestyle="--", alpha=0.5)

    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, bbox_inches="tight", dpi=130)
    plt.close(fig)
    return fig


def plot_confusion_matrices(eval_details: Dict[str, Any], save_path: Optional[str] = None) -> plt.Figure:
    """Plot confusion matrices for all 3 models in Scenario A (Early) and the 3 models in Scenario B (Full)."""
    model_names = list(eval_details["early"].keys())
    fig, axes = plt.subplots(2, len(model_names), figsize=(4.8 * len(model_names), 8.2))

    for row_idx, (sc_key, sc_label) in enumerate([
        ("early", "Scénario A (Sans G1/G2)"),
        ("full", "Scénario B (Avec G1/G2)"),
    ]):
        for col_idx, m_name in enumerate(model_names):
            ax = axes[row_idx, col_idx]
            cm = np.array(eval_details[sc_key][m_name]["confusion_matrix"])
            f1_m = eval_details[sc_key][m_name]["f1_macro"]
            acc_m = eval_details[sc_key][m_name]["accuracy"]
            sns.heatmap(
                cm,
                annot=True,
                fmt="d",
                cmap="Blues" if row_idx == 0 else "Greens",
                cbar=False,
                xticklabels=["Faible", "Moyen", "Élevé"],
                yticklabels=["Faible", "Moyen", "Élevé"],
                ax=ax,
            )
            ax.set_title(f"{sc_label}\n{m_name} (Acc={acc_m:.2f}, F1={f1_m:.2f})", fontsize=9.5, fontweight="bold")
            ax.set_xlabel("Classe Prédite")
            ax.set_ylabel("Classe Réelle")

    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, bbox_inches="tight", dpi=130)
    plt.close(fig)
    return fig


def plot_feature_importances(best_selection: Dict[str, Any], save_path: Optional[str] = None) -> plt.Figure:
    """Plot Top 12 most important features for selected Early and Full models."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.6))

    for ax, (sc_key, title, color) in zip(
        axes,
        [
            ("early", "Top 12 Variables — Modèle Retenu Scénario A (Sans G1/G2)", "#2c7bb6"),
            ("full", "Top 12 Variables — Modèle Retenu Scénario B (Avec G1/G2)", "#8e44ad"),
        ],
    ):
        top_df = pd.DataFrame(best_selection[sc_key]["top_features"]).head(12).iloc[::-1]
        m_name = best_selection[sc_key]["selected_model"]
        ax.barh(top_df["feature"], top_df["importance"], color=color, edgecolor="black", alpha=0.88)
        for idx, val in enumerate(top_df["importance"]):
            ax.text(val + 0.005, idx, f"{val:.3f}", va="center", fontsize=8.5)
        ax.set_title(f"{title}\n({m_name})", fontsize=10.5, fontweight="bold")
        ax.set_xlabel("Importance relative normalisée")
        ax.set_xlim(0, top_df["importance"].max() * 1.22)
        ax.grid(axis="x", linestyle="--", alpha=0.5)

    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, bbox_inches="tight", dpi=130)
    plt.close(fig)
    return fig


if __name__ == "__main__":
    meta = evaluate_and_select_models(subject="mat")
    for sc in ["early", "full"]:
        sel = meta["best_selection"][sc]
        print(f"[{sc}] Best model: {sel['selected_model']} | Metrics: {sel['metrics']['accuracy']} Acc, {sel['metrics']['f1_macro']} F1-macro")
