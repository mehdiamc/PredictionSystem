"""
Generates and executes Week 4 & Week 5 Jupyter Notebooks:
- notebooks/03_model_training_and_tuning.ipynb (Week 4)
- notebooks/04_model_evaluation_and_selection.ipynb (Week 5)
"""

import base64
import contextlib
import io
import json
import os
import sys

mpl_dir = os.path.join(os.environ.get("TEMP", os.getcwd()), "mpl_cache")
os.makedirs(mpl_dir, exist_ok=True)
os.environ["MPLCONFIGDIR"] = mpl_dir

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
NB4_PATH = os.path.join(ROOT_DIR, "notebooks", "03_model_training_and_tuning.ipynb")
NB5_PATH = os.path.join(ROOT_DIR, "notebooks", "04_model_evaluation_and_selection.ipynb")


def execute_and_save_notebook(cells, out_path):
    ctx = {}
    exec_count = 1
    orig_cwd = os.getcwd()
    os.chdir(os.path.dirname(out_path))
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        for cell in cells:
            if cell["cell_type"] == "code":
                code = "".join(cell["source"]).replace("plt.show()", "")
                out_io, err_io = io.StringIO(), io.StringIO()
                plt.close("all")
                with contextlib.redirect_stdout(out_io), contextlib.redirect_stderr(err_io):
                    exec(code, ctx)
                outputs = []
                if out_io.getvalue():
                    outputs.append({"name": "stdout", "output_type": "stream", "text": out_io.getvalue().splitlines(keepends=True)})
                if err_io.getvalue():
                    outputs.append({"name": "stderr", "output_type": "stream", "text": err_io.getvalue().splitlines(keepends=True)})
                for fnum in plt.get_fignums():
                    fig = plt.figure(fnum)
                    buf = io.BytesIO()
                    fig.savefig(buf, format="png", bbox_inches="tight", dpi=115)
                    buf.seek(0)
                    outputs.append({
                        "data": {"image/png": base64.b64encode(buf.read()).decode("utf-8"), "text/plain": ["<Figure>"]},
                        "metadata": {},
                        "output_type": "display_data",
                    })
                plt.close("all")
                cell["outputs"] = outputs
                cell["execution_count"] = exec_count
                exec_count += 1
    finally:
        os.chdir(orig_cwd)

    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3 (ipykernel)", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.11.15"},
        },
        "nbformat": 4,
        "nbformat_minor": 4,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2, ensure_ascii=False)
    print(f"[OK] Saved executed notebook ({exec_count-1} code cells): {out_path}")


nb4_cells = [
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "# PFA — Prédiction des Performances Académiques par Machine Learning\n",
            "## Semaine 4 : Entraînement des Modèles, Validation Croisée & Réglage des Hyperparamètres\n\n",
            "**Étudiant :** Amchich El mehdi (DSIC 5 — EMSI) | **Encadrante :** Mme FARIS SOPHIA\n\n",
            "### Objectifs\n",
            "1. Charger les jeux `train/test` stratifiés (80% / 20%) pour les scénarios **A (Sans G1/G2)** et **B (Avec G1/G2)**.\n",
            "2. Construire des pipelines `Scikit-Learn` (`StandardScaler` + Classifieur) évitant toute fuite entre plis.\n",
            "3. Entraîner et optimiser **3 familles d'algorithmes** (`LogisticRegression`, `RandomForest`, `GradientBoosting`) par `GridSearchCV` avec validation croisée stratifiée **5-fold** (`scoring='f1_macro'`)."
        ],
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "import json, os, sys\n",
            "import pandas as pd\n",
            "project_root = os.path.abspath(os.path.join(os.getcwd(), '..'))\n",
            "if project_root not in sys.path:\n",
            "    sys.path.insert(0, project_root)\n",
            "from src.modeling import load_split_data, get_model_search_spaces\n\n",
            "X_tr_e, X_te_e, y_tr_e, y_te_e = load_split_data('mat', 'early')\n",
            "X_tr_f, X_te_f, y_tr_f, y_te_f = load_split_data('mat', 'full')\n",
            "print(f'Scénario A (Early) : Train={X_tr_e.shape}, Test={X_te_e.shape}')\n",
            "print(f'Scénario B (Full)  : Train={X_tr_f.shape}, Test={X_te_f.shape}')\n",
            "print('\\nGrilles d hyperparamètres explorées :')\n",
            "for name, spec in get_model_search_spaces().items():\n",
            "    print(f'- {name}: {spec[\"param_grid\"]}')"
        ],
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "with open(os.path.join('..', 'models', 'training_summary_mat.json'), 'r', encoding='utf-8') as f:\n",
            "    summary = json.load(f)\n\n",
            "rows = []\n",
            "for sc_key in ['early', 'full']:\n",
            "    for m_name, m_info in summary[sc_key]['models'].items():\n",
            "        rows.append({\n",
            "            'Scénario': 'A (Sans G1/G2)' if sc_key == 'early' else 'B (Avec G1/G2)',\n",
            "            'Modèle': m_name,\n",
            "            'CV F1-Macro (5-fold)': m_info['cv_best_f1_macro'],\n",
            "            'Écart-type CV': m_info['cv_std_f1_macro'],\n",
            "            'Temps (s)': m_info['training_time_sec'],\n",
            "            'Meilleurs Hyperparamètres': str(m_info['best_params']),\n",
            "        })\n\n",
            "df_cv = pd.DataFrame(rows)\n",
            "print('=== Résultats de la Validation Croisée Stratifiée (5-Fold GridSearchCV) ===')\n",
            "print(df_cv.to_string(index=False))"
        ],
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "### Synthèse de la Semaine 4\n",
            "- Les **6 pipelines optimisés** (3 modèles × 2 scénarios) ont été entraînés et sauvegardés au format `.joblib` dans `models/`.\n",
            "- En **Scénario A (détection précoce)**, les 3 modèles obtiennent des scores F1-macro en validation croisée très proches autour de **0.49–0.50**.\n",
            "- En **Scénario B (avec G1/G2)**, les scores montent à **0.82–0.87** grâce à la forte corrélation des notes de période."
        ],
    },
]

nb5_cells = [
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "# PFA — Prédiction des Performances Académiques par Machine Learning\n",
            "## Semaine 5 : Évaluation, Matrices de Confusion, Importance des Variables & Sélection\n\n",
            "**Étudiant :** Amchich El mehdi (DSIC 5 — EMSI) | **Encadrante :** Mme FARIS SOPHIA\n\n",
            "### Objectifs\n",
            "1. Évaluer tous les modèles sur le **jeu de test indépendant (20%)** avec les **5 métriques** : Accuracy, Précision, Rappel, F1-score et Matrice de confusion.\n",
            "2. Visualiser l'**importance des variables** pour interpréter les décisions.\n",
            "3. Sélectionner et sauvegarder les modèles finaux (`best_model_early.joblib` et `best_model_full.joblib`)."
        ],
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "import json, os, sys\n",
            "import pandas as pd\n",
            "import matplotlib.pyplot as plt\n",
            "import matplotlib.image as mpimg\n\n",
            "df_comp = pd.read_csv(os.path.join('..', 'reports', 'comparatif_modeles.csv'))\n",
            "print('=== Tableau Comparatif Final sur Jeu de Test (N=79) ===')\n",
            "print(df_comp.drop(columns=['scenario_key']).to_string(index=False))"
        ],
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "for fname in ['06_comparatif_modeles.png', '07_matrices_confusion.png', '08_importance_variables.png']:\n",
            "    img = mpimg.imread(os.path.join('..', 'reports', 'figures', fname))\n",
            "    fig, ax = plt.subplots(figsize=(13, 6))\n",
            "    ax.imshow(img)\n",
            "    ax.axis('off')\n",
            "    plt.show()"
        ],
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "with open(os.path.join('..', 'models', 'model_metadata.json'), 'r', encoding='utf-8') as f:\n",
            "    meta = json.load(f)\n\n",
            "for sc in ['early', 'full']:\n",
            "    sel = meta['best_selection'][sc]\n",
            "    print(f'=== Modèle Retenu ({sc.upper()}) : {sel[\"selected_model\"]} ===')\n",
            "    print(f'- Accuracy : {sel[\"metrics\"][\"accuracy\"]:.4f}')\n",
            "    print(f'- F1-Macro : {sel[\"metrics\"][\"f1_macro\"]:.4f}')\n",
            "    print('- Top 5 variables :', [(x['feature'], x['importance']) for x in sel['top_features'][:5]])\n",
            "    print('')"
        ],
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "### Justification du Choix des Modèles\n",
            "- **Scénario A (Détection Précoce sans $G_1/G_2$) :** **`LogisticRegression`** est retenue (`Accuracy = 0.4684`, `F1-Macro = 0.4518`). À performance équivalente avec Random Forest, la régression logistique régularisée est plus simple, rapide à inférer, moins sujette au surapprentissage sur 316 lignes d'entraînement et directement interprétable.\n",
            "- **Scénario B (Suivi Semestriel avec $G_1/G_2$) :** **`GradientBoosting`** est retenu (`Accuracy = 0.8987`, `F1-Macro = 0.9025`)."
        ],
    },
]

execute_and_save_notebook(nb4_cells, NB4_PATH)
execute_and_save_notebook(nb5_cells, NB5_PATH)
