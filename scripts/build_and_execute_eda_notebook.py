"""
Script to generate and execute the Jupyter Notebook for Week 3:
notebooks/02_exploratory_data_analysis.ipynb
Executes code cells in a shared namespace and embeds both stdout and PNG plots
directly into the notebook cell outputs.
"""

import base64
import contextlib
import io
import json
import os
import sys

# Ensure matplotlib writes its cache to a writable temp folder
mpl_dir = os.path.join(os.environ.get("TEMP", os.getcwd()), "mpl_cache")
os.makedirs(mpl_dir, exist_ok=True)
os.environ["MPLCONFIGDIR"] = mpl_dir

NOTEBOOK_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "notebooks", "02_exploratory_data_analysis.ipynb")
)

notebook_cells = [
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "# PFA — Prédiction des Performances Académiques par Machine Learning\n",
            "## Semaine 3 : Analyse Exploratoire des Données (EDA)\n",
            "\n",
            "**Établissement :** École Marocaine des Sciences de l'Ingénieur (EMSI)  \n",
            "**Filière :** Ingénierie DSIC — 5ème Année (2025/2026)  \n",
            "**Étudiant :** Amchich El mehdi  \n",
            "**Encadrante Académique :** Mme FARIS SOPHIA  \n",
            "\n",
            "---\n",
            "\n",
            "### Objectifs de la Semaine 3 (Cahier des Charges)\n",
            "1. Calculer et interpréter les **statistiques descriptives** des variables numériques et catégorielles.\n",
            "2. Analyser la **distribution de la note finale $G_3$** et la **répartition des 3 classes** (`faible`, `moyen`, `élevé`).\n",
            "3. Construire et interpréter la **matrice de corrélation** (identification des variables explicatives et du *Data Leakage* via $G_1, G_2$).\n",
            "4. Visualiser les **relations entre variables clés et performance** (`failures`, `studytime`, `absences`, `Medu`, `higher`, `goout`, etc.).\n",
            "5. Diagnostiquer le **déséquilibre éventuel des classes** entre Mathématiques ($N=395$) et Portugais ($N=649$) pour préparer l'entraînement (Semaine 4)."
        ],
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 1. Configuration et Chargement des Données Nettoyées"
        ],
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "import os\n",
            "import sys\n",
            "import pandas as pd\n",
            "import numpy as np\n",
            "import matplotlib\n",
            "matplotlib.use('Agg')\n",
            "import matplotlib.pyplot as plt\n",
            "import seaborn as sns\n",
            "\n",
            "project_root = os.path.abspath(os.path.join(os.getcwd(), '..'))\n",
            "if project_root not in sys.path:\n",
            "    sys.path.insert(0, project_root)\n",
            "\n",
            "from src.eda import (\n",
            "    compute_descriptive_stats,\n",
            "    compute_class_balance,\n",
            "    compute_correlations_with_target,\n",
            "    plot_grade_and_class_distribution,\n",
            "    plot_correlation_analysis,\n",
            "    plot_key_numeric_relationships,\n",
            "    plot_categorical_lifestyle_factors,\n",
            "    plot_imbalance_diagnostic,\n",
            ")\n",
            "\n",
            "df_mat = pd.read_csv(os.path.join('..', 'data', 'processed', 'student_mat_cleaned.csv'))\n",
            "df_por = pd.read_csv(os.path.join('..', 'data', 'processed', 'student_por_cleaned.csv'))\n",
            "FIG_DIR = os.path.join('..', 'reports', 'figures')\n",
            "os.makedirs(FIG_DIR, exist_ok=True)\n",
            "\n",
            "print(f'Mathématiques : {df_mat.shape[0]} étudiants x {df_mat.shape[1]} colonnes')\n",
            "print(f'Portugais     : {df_por.shape[0]} étudiants x {df_por.shape[1]} colonnes')"
        ],
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 2. Statistiques Descriptives Globales\n",
            "Nous examinons les tendances centrales (moyenne, médiane), la dispersion (écart-type, min/max) et l'asymétrie (*skewness*) des attributs numériques."
        ],
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "stats_mat = compute_descriptive_stats(df_mat)\n",
            "print('=== Statistiques Descriptives — Cohorte Mathématiques (N=395) ===')\n",
            "print(stats_mat.to_string())\n",
            "\n",
            "# Vérification du cas particulier G3 == 0\n",
            "n_zero = (df_mat['G3'] == 0).sum()\n",
            "zero_abs = (df_mat.loc[df_mat['G3'] == 0, 'absences'] == 0).all()\n",
            "print(f'\\nObservation critique : {n_zero} étudiants ({n_zero/len(df_mat)*100:.1f}%) ont G3 = 0.')\n",
            "print(f'Tous ces étudiants ont absences == 0 ? {zero_abs} (profil probable : abandon / non-présentation à l examen final).')"
        ],
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "### Interprétation des Statistiques Descriptives\n",
            "- **Âge (`age`) :** Moyenne de **16.70 ans** (médiane 17, étendue de 15 à 22 ans), correspondant à des lycéens.\n",
            "- **Absences (`absences`) :** Moyenne de **5.71** mais médiane de **4.0** avec un maximum de **75** (forte asymétrie positive `skew = 3.67`), ce qui justifie la standardisation ou l'usage d'arbres de décision robustes aux valeurs extrêmes.\n",
            "- **Échecs passés (`failures`) :** Très concentré sur `0` (médiane = 0, moyenne = 0.33), mais fortement asymétrique (`skew = 2.39`).\n",
            "- **Note finale (`G3`) :** Moyenne de **10.42 / 20** (médiane 11.0, écart-type 4.58), juste au-dessus du seuil de validation de 10/20. Un pic notable de **38 zéros (`G3 = 0`)** correspond à des élèves n'ayant pas passé l'évaluation finale."
        ],
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 3. Répartition des Notes Finales et des 3 Classes Cibles\n",
            "Nous visualisons la distribution continue de $G_3$ avec les seuils académiques ($10$ et $14$) ainsi que les effectifs des trois classes (`faible`, `moyen`, `élevé`) sur Mathématiques et Portugais."
        ],
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "bal_mat = compute_class_balance(df_mat)\n",
            "bal_por = compute_class_balance(df_por)\n",
            "\n",
            "print('=== Répartition des Classes — Mathématiques ===')\n",
            "print(bal_mat['table'])\n",
            "print('\\n=== Répartition des Classes — Portugais ===')\n",
            "print(bal_por['table'])\n",
            "\n",
            "fig1 = plot_grade_and_class_distribution(\n",
            "    df_mat, df_por, save_path=os.path.join(FIG_DIR, '01_distribution_g3_et_classes.png')\n",
            ")\n",
            "plt.show()"
        ],
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "### Interprétation\n",
            "- Sur la cohorte **Mathématiques ($N=395$)**, les trois classes sont bien représentées : **Moyen (41.8%, n=165)**, **Faible (32.9%, n=130)** et **Élevé (25.3%, n=100)**.\n",
            "- Sur la cohorte **Portugais ($N=649$)**, les notes sont globalement plus élevées : **54.7% Moyen**, **29.9% Élevé**, et seulement **15.4% Faible**."
        ],
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 4. Matrice de Corrélation et Analyse de la Fuite de Données\n",
            "Nous analysons les corrélations linéaires de Pearson entre l'ensemble des variables numériques et la note finale $G_3$."
        ],
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "corr_g3 = compute_correlations_with_target(df_mat, 'G3')\n",
            "print('=== Corrélations avec la note finale G3 (Mathématiques) ===')\n",
            "print(corr_g3.to_string())\n",
            "\n",
            "r_abs_active = df_mat.loc[df_mat['G3'] > 0, ['absences', 'G3']].corr().iloc[0, 1]\n",
            "print(f'\\nCorrélation (absences, G3) sur tous les élèves   : {corr_g3[\"absences\"]:+.3f}')\n",
            "print(f'Corrélation (absences, G3) hors abandons G3=0   : {r_abs_active:+.3f}')\n",
            "\n",
            "fig2 = plot_correlation_analysis(\n",
            "    df_mat, save_path=os.path.join(FIG_DIR, '02_matrice_correlation.png')\n",
            ")\n",
            "plt.show()"
        ],
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "### Interprétation de la Matrice de Corrélation\n",
            "1. **Confirmation du Data Leakage ($G_1, G_2$) :** $G_2$ ($r = +0.905$) et $G_1$ ($r = +0.801$) dominent toutes les autres variables. Leur exclusion dans notre **Scénario A (Détection précoce)** est indispensable pour évaluer la véritable capacité prédictive des indicateurs socio-éducatifs.\n",
            "2. **Prédicteurs précoces les plus corrélés :**\n",
            "   - `failures` ($r = -0.360$) : facteur de risque numéro 1.\n",
            "   - `Medu` ($r = +0.217$) et `Fedu` ($r = +0.152$) : le niveau d'éducation des parents favorise la réussite.\n",
            "   - `age` ($r = -0.162$) : les élèves plus âgés (souvent redoublants) obtiennent de moins bonnes notes.\n",
            "   - `goout` ($r = -0.133$) : les sorties fréquentes sont associées à une baisse de performance.\n",
            "3. **Effet masqué des absences :** Sur l'ensemble brut, `absences` affiche $r = +0.034$ à cause des 38 zéros (`G3=0, absences=0`). En isolant les étudiants évalués (`G3 > 0`), l'assiduité retrouve une relation négative nette (**$r = -0.213$**)."
        ],
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 5. Visualisation des Relations entre Variables Clés et Performance\n",
            "Nous explorons en détail l'effet des variables académiques et familiales majeures (`failures`, `studytime`, `Medu`, `absences`) ainsi que des facteurs comportementaux et catégoriels (`higher`, `schoolsup`, `paid`, `internet`, `romantic`, `goout`)."
        ],
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "print('=== Taux des classes (%) selon le nombre d échecs passés (failures) ===')\n",
            "print((pd.crosstab(df_mat['failures'], df_mat['target'], normalize='index')[['faible', 'moyen', 'élevé']] * 100).round(1))\n",
            "\n",
            "print('\\n=== Taux des classes (%) selon le temps d étude hebdomadaire (studytime) ===')\n",
            "print((pd.crosstab(df_mat['studytime'], df_mat['target'], normalize='index')[['faible', 'moyen', 'élevé']] * 100).round(1))\n",
            "\n",
            "fig3 = plot_key_numeric_relationships(\n",
            "    df_mat, save_path=os.path.join(FIG_DIR, '03_impact_variables_cles.png')\n",
            ")\n",
            "plt.show()"
        ],
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "print('=== Taux des classes (%) selon le projet d études supérieures (higher) ===')\n",
            "print((pd.crosstab(df_mat['higher'], df_mat['target'], normalize='index')[['faible', 'moyen', 'élevé']] * 100).round(1))\n",
            "\n",
            "print('\\n=== Taux des classes (%) selon les sorties (goout) ===')\n",
            "print((pd.crosstab(df_mat['goout'], df_mat['target'], normalize='index')[['faible', 'moyen', 'élevé']] * 100).round(1))\n",
            "\n",
            "fig4 = plot_categorical_lifestyle_factors(\n",
            "    df_mat, save_path=os.path.join(FIG_DIR, '04_facteurs_sociaux_comportementaux.png')\n",
            ")\n",
            "plt.show()"
        ],
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "### Interprétation des Relations Variables / Performance\n",
            "- **Échecs antérieurs (`failures`) :** Sans échec (`0`), seulement **25.0%** des élèves sont en classe *Faible* et **31.1%** atteignent le niveau *Élevé*. Dès **1 échec**, le taux d'échec double à **52.0%**, et atteint **82.4%** pour 2 échecs.\n",
            "- **Projet d'études supérieures (`higher`) :** Aucun des élèves ne souhaitant pas poursuivre d'études supérieures (`higher = no`, n=20) n'atteint la classe *Élevé* (**0.0%**), et **65.0%** se situent en classe *Faible*.\n",
            "- **Temps d'étude (`studytime`) :** La proportion de niveau *Élevé* progresse nettement à partir de 5h par semaine (`studytime = 3` ou `4`).\n",
            "- **Sorties entre amis (`goout`) :** Les sorties très fréquentes (`goout = 4` ou `5`) augmentent sensiblement la part de la classe *Faible*.\n",
            "- **Soutien scolaire (`schoolsup`) :** Paradoxalement, les élèves bénéficiant d'un soutien scolaire à l'école ont plus souvent une note *Faible* car ce dispositif est attribué **a posteriori** aux élèves déjà en difficulté (causalité inverse)."
        ],
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 6. Identification du Déséquilibre Éventuel des Classes\n",
            "Nous quantifions le ratio de déséquilibre (*Imbalance Ratio* = effectif de la classe majoritaire / effectif de la classe minoritaire) sur les deux cohortes afin d'orienter les choix de modélisation pour la Semaine 4."
        ],
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "print(f'Mathématiques -> Ratio Max/Min = {bal_mat[\"imbalance_ratio\"]:.2f}x (Majoritaire: {bal_mat[\"majority_class\"]}, Minoritaire: {bal_mat[\"minority_class\"]})')\n",
            "print(f'Portugais     -> Ratio Max/Min = {bal_por[\"imbalance_ratio\"]:.2f}x (Majoritaire: {bal_por[\"majority_class\"]}, Minoritaire: {bal_por[\"minority_class\"]})')\n",
            "\n",
            "fig5 = plot_imbalance_diagnostic(\n",
            "    df_mat, df_por, save_path=os.path.join(FIG_DIR, '05_comparaison_desequilibre_mat_por.png')\n",
            ")\n",
            "plt.show()"
        ],
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 7. Synthèse de l'EDA & Recommandations pour la Semaine 4\n",
            "\n",
            "1. **Équilibre des classes :**\n",
            "   - Sur **Mathématiques (jeu principal)**, le ratio de déséquilibre est modéré (**1.65x**) : un découpage stratifié et l'évaluation par **F1-score macro** suffisent sans sur-échantillonnage artificiel agressif.\n",
            "   - Sur **Portugais**, le déséquilibre est plus prononcé (**3.55x**, classe `faible` à 15.4%) : l'option `class_weight='balanced'` ou `SMOTE` devra être testée en Semaine 4 si ce jeu est modélisé.\n",
            "2. **Prétraitement validé :** Les corrélations non-linéaires (anomalie `G3=0`, effet de seuil sur `failures` et `absences`) montrent qu'un modèle ensembliste non-linéaire (**Random Forest**) complétera utilement un modèle linéaire régularisé (**Régression Logistique**).\n",
            "3. **Difficulté réaliste du problème sans $G_1/G_2$ :** Les corrélations individuelles des variables socio-éducatives avec $G_3$ restent modérées ($|r| \\le 0.36$), ce qui anticipe des performances réalistes mais non parfaites en détection précoce — un point clé pour l'analyse des limites (O8)."
        ],
    },
]

# Execute cells and capture stdout + matplotlib PNG images into cell outputs
execution_context = {}
exec_count = 1
original_cwd = os.getcwd()
notebook_dir = os.path.dirname(NOTEBOOK_PATH)
os.chdir(notebook_dir)

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    for cell in notebook_cells:
        if cell["cell_type"] == "code":
            # Replace plt.show() with custom capture or intercept figures after exec
            cell_code = "".join(cell["source"]).replace("plt.show()", "")
            stdout_capture = io.StringIO()
            stderr_capture = io.StringIO()

            plt.close("all")
            with contextlib.redirect_stdout(stdout_capture), contextlib.redirect_stderr(stderr_capture):
                exec(cell_code, execution_context)

            outputs = []
            out_str = stdout_capture.getvalue()
            err_str = stderr_capture.getvalue()

            if out_str:
                outputs.append({
                    "name": "stdout",
                    "output_type": "stream",
                    "text": out_str.splitlines(keepends=True),
                })
            if err_str:
                outputs.append({
                    "name": "stderr",
                    "output_type": "stream",
                    "text": err_str.splitlines(keepends=True),
                })

            # Capture any open matplotlib figures as PNG base64 display_data
            for fig_num in plt.get_fignums():
                fig = plt.figure(fig_num)
                buf = io.BytesIO()
                fig.savefig(buf, format="png", bbox_inches="tight", dpi=115)
                buf.seek(0)
                img_b64 = base64.b64encode(buf.read()).decode("utf-8")
                outputs.append({
                    "data": {
                        "image/png": img_b64,
                        "text/plain": ["<Figure size rendered>"],
                    },
                    "metadata": {},
                    "output_type": "display_data",
                })
            plt.close("all")

            cell["outputs"] = outputs
            cell["execution_count"] = exec_count
            exec_count += 1
finally:
    os.chdir(original_cwd)

notebook_dict = {
    "cells": notebook_cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3 (ipykernel)",
            "language": "python",
            "name": "python3",
        },
        "language_info": {
            "codemirror_mode": {"name": "ipython", "version": 3},
            "file_extension": ".py",
            "mimetype": "text/x-python",
            "name": "python",
            "nbconvert_exporter": "python",
            "pygments_lexer": "ipython3",
            "version": "3.11.15",
        },
    },
    "nbformat": 4,
    "nbformat_minor": 4,
}

with open(NOTEBOOK_PATH, "w", encoding="utf-8") as f:
    json.dump(notebook_dict, f, indent=2, ensure_ascii=False)

print(f"Successfully generated and executed Week 3 EDA notebook ({exec_count-1} code cells) at: {NOTEBOOK_PATH}")
