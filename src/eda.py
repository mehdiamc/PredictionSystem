"""
Exploratory Data Analysis (EDA) module.
Provides statistical summaries, class-imbalance diagnostics, correlation analyses,
and standardized publication-quality Matplotlib/Seaborn visualizations.
"""

import os
from typing import Dict, Any, Tuple, Optional, List
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

CLASS_ORDER = ["faible", "moyen", "élevé"]
CLASS_LABELS_FR = {
    "faible": "Faible (<10)",
    "moyen": "Moyen (10-13)",
    "élevé": "Élevé (≥14)",
}
CLASS_COLORS = {
    "faible": "#e74c3c",
    "moyen": "#f39c12",
    "élevé": "#27ae60",
}


def compute_descriptive_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Return extended descriptive statistics for numeric columns."""
    num_df = df.select_dtypes(include=["int64", "float64"]).drop(
        columns=["target_encoded"], errors="ignore"
    )
    stats = num_df.describe().T[["count", "mean", "std", "min", "25%", "50%", "75%", "max"]]
    stats["skew"] = num_df.skew()
    return stats.round(3)


def compute_class_balance(df: pd.DataFrame, target_col: str = "target") -> Dict[str, Any]:
    """Compute counts, proportions, and imbalance ratio (max/min class count)."""
    counts = df[target_col].value_counts().reindex(CLASS_ORDER, fill_value=0)
    props = (counts / len(df) * 100).round(2)
    min_count = int(counts.min())
    max_count = int(counts.max())
    imbalance_ratio = round(max_count / min_count, 2) if min_count > 0 else float("inf")

    table = pd.DataFrame({
        "Effectif": counts,
        "Proportion (%)": props,
    })
    return {
        "table": table,
        "n_total": int(len(df)),
        "imbalance_ratio": imbalance_ratio,
        "minority_class": counts.idxmin(),
        "majority_class": counts.idxmax(),
    }


def compute_correlations_with_target(
    df: pd.DataFrame, target_col: str = "G3"
) -> pd.Series:
    """Compute Pearson correlations of all numeric features against target_col."""
    num_df = df.select_dtypes(include=["int64", "float64"]).drop(
        columns=["target_encoded"], errors="ignore"
    )
    corr = num_df.corr()[target_col].drop(labels=[target_col], errors="ignore")
    return corr.sort_values(ascending=False).round(3)


def _setup_style() -> None:
    """Configure consistent Matplotlib/Seaborn style."""
    if "seaborn-v0_8-whitegrid" in plt.style.available:
        plt.style.use("seaborn-v0_8-whitegrid")
    else:
        sns.set_theme(style="whitegrid")
    plt.rcParams.update({
        "figure.dpi": 130,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "font.size": 10,
    })


def plot_grade_and_class_distribution(
    df_mat: pd.DataFrame,
    df_por: Optional[pd.DataFrame] = None,
    save_path: Optional[str] = None,
) -> plt.Figure:
    """
    Plot continuous G3 distribution with threshold cutoffs (10, 14)
    and class balance across Mathematics (and optionally Portuguese).
    """
    _setup_style()
    n_cols = 3 if df_por is not None else 2
    fig, axes = plt.subplots(1, n_cols, figsize=(5.5 * n_cols, 4.6))

    # 1. G3 Histogram + KDE (Math)
    ax0 = axes[0]
    sns.histplot(df_mat["G3"], bins=21, kde=True, color="#2c7bb6", edgecolor="white", ax=ax0)
    ax0.axvline(10, color="#e74c3c", linestyle="--", linewidth=2, label="Seuil Faible/Moyen (10)")
    ax0.axvline(14, color="#27ae60", linestyle="--", linewidth=2, label="Seuil Moyen/Élevé (14)")
    ax0.set_title("Distribution de G3 — Mathématiques (N=395)")
    ax0.set_xlabel("Note finale G3 (/20)")
    ax0.set_ylabel("Nombre d'étudiants")
    ax0.legend(fontsize=8)

    # 2. Class distribution (Math)
    ax1 = axes[1]
    counts_mat = df_mat["target"].value_counts().reindex(CLASS_ORDER)
    bars1 = ax1.bar(
        [CLASS_LABELS_FR[c] for c in CLASS_ORDER],
        counts_mat.values,
        color=[CLASS_COLORS[c] for c in CLASS_ORDER],
        edgecolor="black",
        alpha=0.88,
    )
    for bar, val in zip(bars1, counts_mat.values):
        pct = val / len(df_mat) * 100
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 4,
            f"{val}\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
        )
    ax1.set_title("Répartition des 3 Classes — Maths")
    ax1.set_ylabel("Effectif")
    ax1.set_ylim(0, counts_mat.max() * 1.22)

    # 3. Class distribution (Portuguese)
    if df_por is not None:
        ax2 = axes[2]
        counts_por = df_por["target"].value_counts().reindex(CLASS_ORDER)
        bars2 = ax2.bar(
            [CLASS_LABELS_FR[c] for c in CLASS_ORDER],
            counts_por.values,
            color=[CLASS_COLORS[c] for c in CLASS_ORDER],
            edgecolor="black",
            alpha=0.88,
        )
        for bar, val in zip(bars2, counts_por.values):
            pct = val / len(df_por) * 100
            ax2.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 6,
                f"{val}\n({pct:.1f}%)",
                ha="center",
                va="bottom",
                fontsize=9,
                fontweight="bold",
            )
        ax2.set_title("Répartition des 3 Classes — Portugais (N=649)")
        ax2.set_ylabel("Effectif")
        ax2.set_ylim(0, counts_por.max() * 1.22)

    fig.tight_layout()
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        fig.savefig(save_path, bbox_inches="tight")
    return fig


def plot_correlation_analysis(
    df: pd.DataFrame, save_path: Optional[str] = None
) -> plt.Figure:
    """
    Plot full numeric correlation heatmap alongside a ranked barplot of
    correlations with final grade G3 (highlighting G1/G2 leakage vs early features).
    """
    _setup_style()
    num_df = df.select_dtypes(include=["int64", "float64"]).drop(
        columns=["target_encoded"], errors="ignore"
    )
    corr_matrix = num_df.corr()

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(15.5, 6.8), gridspec_kw={"width_ratios": [1.35, 1.0]}
    )

    mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
    sns.heatmap(
        corr_matrix,
        mask=mask,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        center=0,
        vmin=-1,
        vmax=1,
        annot_kws={"size": 7},
        linewidths=0.4,
        ax=ax1,
    )
    ax1.set_title("Matrice de Corrélation de Pearson (Variables Numériques)")

    # Ranked correlation with G3
    corr_g3 = corr_matrix["G3"].drop("G3").sort_values()
    colors = []
    for feat, val in corr_g3.items():
        if feat in ("G1", "G2"):
            colors.append("#8e44ad")  # Data leakage period grades
        elif val >= 0:
            colors.append("#27ae60")
        else:
            colors.append("#e74c3c")

    ax2.barh(corr_g3.index, corr_g3.values, color=colors, edgecolor="black", alpha=0.88)
    ax2.axvline(0, color="black", linewidth=0.9)
    for idx, val in enumerate(corr_g3.values):
        offset = 0.02 if val >= 0 else -0.02
        ha = "left" if val >= 0 else "right"
        ax2.text(val + offset, idx, f"{val:+.2f}", va="center", ha=ha, fontsize=8.5)
    ax2.set_xlim(-0.55, 1.08)
    ax2.set_title("Corrélation avec G3 (Violet = Fuite potentielle G1/G2)")
    ax2.set_xlabel("Coefficient de corrélation (r)")

    fig.tight_layout()
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        fig.savefig(save_path, bbox_inches="tight")
    return fig


def plot_key_numeric_relationships(
    df: pd.DataFrame, save_path: Optional[str] = None
) -> plt.Figure:
    """
    Visualize relationships between G3/performance classes and key predictors:
    failures, studytime, Medu (mother's education), and absences (excluding G3==0 anomaly).
    """
    _setup_style()
    fig, axes = plt.subplots(2, 2, figsize=(13, 9.5))

    # 1. Past failures vs G3
    ax = axes[0, 0]
    sns.boxplot(x="failures", y="G3", data=df, hue="failures", palette="Reds", legend=False, ax=ax)
    ax.axhline(10, color="#e74c3c", linestyle="--", alpha=0.7, linewidth=1.2)
    ax.axhline(14, color="#27ae60", linestyle="--", alpha=0.7, linewidth=1.2)
    ax.set_title("Impact des échecs passés (failures) sur G3")
    ax.set_xlabel("Nombre d'échecs antérieurs")
    ax.set_ylabel("Note finale G3 (/20)")

    # 2. Study time vs performance classes (stacked % bar)
    ax = axes[0, 1]
    ct_study = pd.crosstab(df["studytime"], df["target"], normalize="index")[CLASS_ORDER] * 100
    ct_study.index = ["1 (<2h)", "2 (2-5h)", "3 (5-10h)", "4 (>10h)"]
    ct_study.plot(
        kind="bar",
        stacked=True,
        color=[CLASS_COLORS[c] for c in CLASS_ORDER],
        edgecolor="black",
        ax=ax,
    )
    ax.set_title("Répartition des classes selon le temps d'étude hebdo")
    ax.set_xlabel("Temps d'étude (studytime)")
    ax.set_ylabel("Proportion (%)")
    ax.set_ylim(0, 120)
    ax.tick_params(axis="x", rotation=0)
    ax.legend([CLASS_LABELS_FR[c] for c in CLASS_ORDER], title="Classe", fontsize=8, ncol=3, loc="upper center")

    # 3. Mother's education (Medu) vs G3
    ax = axes[1, 0]
    sns.boxplot(x="Medu", y="G3", data=df, hue="Medu", palette="Blues", legend=False, ax=ax)
    ax.axhline(10, color="#e74c3c", linestyle="--", alpha=0.7, linewidth=1.2)
    ax.set_title("Niveau d'éducation de la mère (Medu) vs G3")
    ax.set_xlabel("Medu (0=aucun, 1=primaire, 2=collège, 3=lycée, 4=supérieur)")
    ax.set_ylabel("Note finale G3 (/20)")

    # 4. Absences vs G3 (highlighting G3==0 anomaly vs active students)
    ax = axes[1, 1]
    df_active = df[df["G3"] > 0]
    df_zero = df[df["G3"] == 0]
    ax.scatter(
        df_active["absences"],
        df_active["G3"],
        c="#2c7bb6",
        alpha=0.65,
        edgecolors="white",
        label=f"Étudiants notés (G3>0, r=-0.21, n={len(df_active)})",
    )
    ax.scatter(
        df_zero["absences"],
        df_zero["G3"],
        c="#e74c3c",
        marker="X",
        s=70,
        label=f"G3=0 / Non-évalués (absences=0, n={len(df_zero)})",
    )
    # Regression line for active students
    m, b = np.polyfit(df_active["absences"], df_active["G3"], 1)
    x_vals = np.linspace(0, df_active["absences"].max(), 100)
    ax.plot(x_vals, m * x_vals + b, color="#1f4e78", linestyle="--", linewidth=2)
    ax.set_title("Absences vs Note finale G3 (Anomalie G3=0 mise en évidence)")
    ax.set_xlabel("Nombre d'absences")
    ax.set_ylabel("Note finale G3 (/20)")
    ax.legend(fontsize=8)

    fig.tight_layout()
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        fig.savefig(save_path, bbox_inches="tight")
    return fig


def plot_categorical_lifestyle_factors(
    df: pd.DataFrame, save_path: Optional[str] = None
) -> plt.Figure:
    """
    Plot stacked class proportions for key binary/lifestyle indicators:
    higher (higher ed aspiration), schoolsup, paid, romantic, internet, goout.
    """
    _setup_style()
    factors = [
        ("higher", "Projet d'études supérieures (higher)"),
        ("schoolsup", "Soutien scolaire école (schoolsup)"),
        ("paid", "Cours particuliers payants (paid)"),
        ("internet", "Accès Internet à domicile (internet)"),
        ("romantic", "Relation amoureuse (romantic)"),
        ("goout", "Fréquence des sorties (goout : 1=très faible à 5=très élevée)"),
    ]

    fig, axes = plt.subplots(2, 3, figsize=(14.5, 8.5))
    axes_flat = axes.flatten()

    for ax, (col, title) in zip(axes_flat, factors):
        ct = pd.crosstab(df[col], df["target"], normalize="index").reindex(columns=CLASS_ORDER) * 100
        ct.plot(
            kind="bar",
            stacked=True,
            color=[CLASS_COLORS[c] for c in CLASS_ORDER],
            edgecolor="black",
            legend=False,
            ax=ax,
        )
        ax.set_title(title, fontsize=10)
        ax.set_xlabel(col)
        ax.set_ylabel("Proportion (%)")
        ax.tick_params(axis="x", rotation=0)

    # Shared legend on top
    handles, _ = axes_flat[0].get_legend_handles_labels()
    fig.legend(
        handles,
        [CLASS_LABELS_FR[c] for c in CLASS_ORDER],
        loc="upper center",
        ncol=3,
        frameon=True,
        fontsize=10,
        bbox_to_anchor=(0.5, 1.02),
    )
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        fig.savefig(save_path, bbox_inches="tight")
    return fig


def plot_imbalance_diagnostic(
    df_mat: pd.DataFrame, df_por: pd.DataFrame, save_path: Optional[str] = None
) -> plt.Figure:
    """
    Compare class proportions and imbalance ratios between Math and Portuguese
    to guide metric selection (F1-macro) and weighting strategies for Week 4.
    """
    _setup_style()
    bal_mat = compute_class_balance(df_mat)
    bal_por = compute_class_balance(df_por)

    comp = pd.DataFrame({
        "Mathématiques (N=395)": bal_mat["table"]["Proportion (%)"],
        "Portugais (N=649)": bal_por["table"]["Proportion (%)"],
    })
    comp.index = [CLASS_LABELS_FR[c] for c in CLASS_ORDER]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.6))

    comp.plot(kind="bar", color=["#2c7bb6", "#6c5ce7"], edgecolor="black", ax=ax1)
    for container in ax1.containers:
        ax1.bar_label(container, fmt="%.1f%%", padding=3, fontsize=8.5)
    ax1.set_title("Comparaison de l'équilibre des classes (%)")
    ax1.set_ylabel("Proportion (%)")
    ax1.set_ylim(0, 68)
    ax1.tick_params(axis="x", rotation=0)

    ratios = [bal_mat["imbalance_ratio"], bal_por["imbalance_ratio"]]
    bars = ax2.bar(
        ["Mathématiques\n(Ratio Max/Min)", "Portugais\n(Ratio Max/Min)"],
        ratios,
        color=["#27ae60", "#f39c12"],
        edgecolor="black",
        width=0.5,
    )
    ax2.axhline(1.0, color="gray", linestyle=":", linewidth=1.2, label="Équilibre parfait (1.0)")
    ax2.axhline(3.0, color="#e74c3c", linestyle="--", linewidth=1.5, label="Seuil de vigilance déséquilibre (3.0)")
    for bar, r in zip(bars, ratios):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.1,
            f"{r:.2f}x",
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="bold",
        )
    ax2.set_title("Diagnostic du ratio de déséquilibre (Max / Min)")
    ax2.set_ylabel("Ratio d'effectif")
    ax2.set_ylim(0, max(ratios) * 1.28)
    ax2.legend(fontsize=8.5)

    fig.tight_layout()
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        fig.savefig(save_path, bbox_inches="tight")
    return fig


def generate_all_eda_figures(
    mat_path: str = "data/processed/student_mat_cleaned.csv",
    por_path: str = "data/processed/student_por_cleaned.csv",
    figures_dir: str = "reports/figures",
) -> Dict[str, str]:
    """Generate and save all Week 3 EDA figures to reports/figures/."""
    df_mat = pd.read_csv(mat_path)
    df_por = pd.read_csv(por_path)
    os.makedirs(figures_dir, exist_ok=True)

    paths = {
        "distribution": os.path.join(figures_dir, "01_distribution_g3_et_classes.png"),
        "correlation": os.path.join(figures_dir, "02_matrice_correlation.png"),
        "numeric_relationships": os.path.join(figures_dir, "03_impact_variables_cles.png"),
        "lifestyle_factors": os.path.join(figures_dir, "04_facteurs_sociaux_comportementaux.png"),
        "imbalance": os.path.join(figures_dir, "05_comparaison_desequilibre_mat_por.png"),
    }

    fig1 = plot_grade_and_class_distribution(df_mat, df_por, paths["distribution"])
    plt.close(fig1)

    fig2 = plot_correlation_analysis(df_mat, paths["correlation"])
    plt.close(fig2)

    fig3 = plot_key_numeric_relationships(df_mat, paths["numeric_relationships"])
    plt.close(fig3)

    fig4 = plot_categorical_lifestyle_factors(df_mat, paths["lifestyle_factors"])
    plt.close(fig4)

    fig5 = plot_imbalance_diagnostic(df_mat, df_por, paths["imbalance"])
    plt.close(fig5)

    return paths


if __name__ == "__main__":
    out = generate_all_eda_figures()
    for name, p in out.items():
        print(f"[OK] Saved {name}: {p}")
