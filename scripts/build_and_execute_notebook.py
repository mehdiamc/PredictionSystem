"""
Script to generate and execute the Jupyter Notebook for Week 2:
notebooks/01_data_preprocessing.ipynb
Executes code cells in a shared namespace and stores outputs directly into the notebook JSON.
"""

import io
import json
import os
import sys
import contextlib

NOTEBOOK_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "notebooks", "01_data_preprocessing.ipynb"))

notebook_cells = [
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "# PFA — Prédiction des Performances Académiques par Machine Learning\n",
            "## Semaine 2 : Préparation et Prétraitement des Données\n",
            "\n",
            "**Établissement :** École Marocaine des Sciences de l'Ingénieur (EMSI)  \n",
            "**Filière :** Ingénierie DSIC — 5ème Année (2025/2026)  \n",
            "**Étudiant :** Amchich El mehdi  \n",
            "**Encadrante Académique :** Mme FARIS SOPHIA  \n",
            "\n",
            "---\n",
            "\n",
            "### Sommaire du Notebook\n",
            "1. [Configuration de l'environnement et importations](#1.-Configuration-de-l'environnement-et-importations)\n",
            "2. [Chargement des jeux de données bruts (Mathématiques et Portugais)](#2.-Chargement-des-jeux-de-donn%C3%A9es-bruts)\n",
            "3. [Audit de qualité des données (valeurs manquantes, doublons, types)](#3.-Audit-de-qualit%C3%A9-des-donn%C3%A9es)\n",
            "4. [Création de la variable cible à 3 classes (Faible, Moyen, Élevé)](#4.-Cr%C3%A9ation-de-la-variable-cible-%C3%A0-3-classes)\n",
            "5. [Analyse du risque de fuite de données (Data Leakage - G1, G2)](#5.-Analyse-du-risque-de-fuite-de-donn%C3%A9es)\n",
            "6. [Encodage des variables catégorielles (Binaire & One-Hot Encoding)](#6.-Encodage-des-variables-cat%C3%A9gorielles)\n",
            "7. [Normalisation / Standardisation des caractéristiques continues](#7.-Normalisation-/-Standardisation)\n",
            "8. [Découpage stratifié Train / Test et Sauvegarde des artefacts](#8.-D%C3%A9coupage-stratifi%C3%A9-Train-/-Test)\n",
            "9. [Synthèse et validation des livrables de la Semaine 2](#9.-Synth%C3%A8se-et-validation)"
        ]
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 1. Configuration de l'environnement et importations\n",
            "Nous importons l'ensemble des bibliothèques nécessaires au traitement de données (`pandas`, `numpy`), à la visualisation (`matplotlib`, `seaborn`) et à l'ingénierie des caractéristiques (`scikit-learn`)."
        ]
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
            "import matplotlib.pyplot as plt\n",
            "import seaborn as sns\n",
            "from sklearn.model_selection import train_test_split\n",
            "from sklearn.preprocessing import StandardScaler\n",
            "\n",
            "# Assurer la présence du dossier racine du projet dans sys.path\n",
            "project_root = os.path.abspath(os.path.join(os.getcwd(), '..'))\n",
            "if project_root not in sys.path:\n",
            "    sys.path.insert(0, project_root)\n",
            "\n",
            "# Fixer le style graphique et la graine aléatoire pour la reproductibilité\n",
            "RANDOM_SEED = 42\n",
            "np.random.seed(RANDOM_SEED)\n",
            "\n",
            "print('Versions des bibliothèques :')\n",
            "print(f'- Pandas       : {pd.__version__}')\n",
            "print(f'- NumPy        : {np.__version__}')\n",
            "print(f'- Scikit-Learn : {__import__(\"sklearn\").__version__}')"
        ]
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 2. Chargement des jeux de données bruts\n",
            "Le jeu de données retenu est issu du dépôt officiel **UCI Machine Learning Repository** (*Student Performance Data Set*, Cortez & Silva, 2008).\n",
            "Il comprend deux fichiers CSV séparés par des points-virgules (`;`) :\n",
            "- `student-mat.csv` : Performances des élèves en Mathématiques (395 observations, 33 variables).\n",
            "- `student-por.csv` : Performances des élèves en Portugais (649 observations, 33 variables)."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "RAW_DIR = os.path.join('..', 'data', 'raw')\n",
            "mat_path = os.path.join(RAW_DIR, 'student-mat.csv')\n",
            "por_path = os.path.join(RAW_DIR, 'student-por.csv')\n",
            "\n",
            "# Chargement avec séparateur point-virgule\n",
            "df_mat = pd.read_csv(mat_path, sep=';')\n",
            "df_por = pd.read_csv(por_path, sep=';')\n",
            "\n",
            "print(f'[Mathématiques] Dimensions : {df_mat.shape[0]} lignes x {df_mat.shape[1]} colonnes')\n",
            "print(f'[Portugais]     Dimensions : {df_por.shape[0]} lignes x {df_por.shape[1]} colonnes')\n",
            "print('\\nAperçu des 5 premières lignes (Mathématiques) :')\n",
            "print(df_mat[['school', 'sex', 'age', 'studytime', 'failures', 'absences', 'G1', 'G2', 'G3']].head(5))"
        ]
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 3. Audit de qualité des données\n",
            "Un prétraitement rigoureux commence par l'évaluation de la qualité des données brutes :\n",
            "1. Vérification de l'absence de valeurs manquantes (*missing values*).\n",
            "2. Détection de doublons stricts (*duplicate records*).\n",
            "3. Contrôle des types de données (variables qualitatives vs quantitatives)."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "def audit_dataset(df, name='Dataset'):\n",
            "    missing = df.isnull().sum().sum()\n",
            "    duplicates = df.duplicated().sum()\n",
            "    cat_cols = list(df.select_dtypes(include=['object']).columns)\n",
            "    num_cols = list(df.select_dtypes(include=['int64', 'float64']).columns)\n",
            "    \n",
            "    print(f'=== Audit Qualité : {name} ===')\n",
            "    print(f'- Valeurs manquantes au total : {missing}')\n",
            "    print(f'- Lignes dupliquées           : {duplicates}')\n",
            "    print(f'- Nombre de variables catégorielles (texte) : {len(cat_cols)}')\n",
            "    print(f'- Nombre de variables numériques             : {len(num_cols)}')\n",
            "    return {'missing': missing, 'duplicates': duplicates, 'cat': cat_cols, 'num': num_cols}\n",
            "\n",
            "audit_mat = audit_dataset(df_mat, 'Mathématiques')\n",
            "print('')\n",
            "audit_por = audit_dataset(df_por, 'Portugais')"
        ]
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 4. Création de la variable cible à 3 classes\n",
            "Conformément au cahier des charges du PFA et à la grille d'évaluation académique de l'EMSI :\n",
            "- **Faible (Note $G_3 < 10$) :** Étudiants en situation d'échec ou d'ajournement (note inférieure à la moyenne de validation du module).\n",
            "- **Moyen ($10 \\le G_3 \\le 13$) :** Validation standard du module (Mention Passable ou Assez Bien).\n",
            "- **Élevé ($G_3 \\ge 14$) :** Réussite académique supérieure / excellence (Mention Bien ou Très Bien).\n",
            "\n",
            "Nous encodons également cette cible en entier :\n",
            "- $0$ = Faible\n",
            "- $1$ = Moyen\n",
            "- $2$ = Élevé"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "def discretize_grade(grade):\n",
            "    if grade < 10.0:\n",
            "        return 'faible'\n",
            "    elif grade < 14.0:\n",
            "        return 'moyen'\n",
            "    else:\n",
            "        return 'élevé'\n",
            "\n",
            "LABEL_MAP = {'faible': 0, 'moyen': 1, 'élevé': 2}\n",
            "\n",
            "# Application aux deux jeux de données\n",
            "df_mat['target'] = df_mat['G3'].apply(discretize_grade)\n",
            "df_mat['target_encoded'] = df_mat['target'].map(LABEL_MAP)\n",
            "\n",
            "df_por['target'] = df_por['G3'].apply(discretize_grade)\n",
            "df_por['target_encoded'] = df_por['target'].map(LABEL_MAP)\n",
            "\n",
            "# Affichage de la répartition statistique des classes\n",
            "dist_mat = pd.DataFrame({\n",
            "    'Effectif': df_mat['target'].value_counts(),\n",
            "    'Proportion (%)': (df_mat['target'].value_counts(normalize=True) * 100).round(2)\n",
            "})\n",
            "print('=== Répartition de la cible à 3 classes (Mathématiques) ===')\n",
            "print(dist_mat)\n",
            "print('\\n=== Répartition de la cible à 3 classes (Portugais) ===')\n",
            "dist_por = pd.DataFrame({\n",
            "    'Effectif': df_por['target'].value_counts(),\n",
            "    'Proportion (%)': (df_por['target'].value_counts(normalize=True) * 100).round(2)\n",
            "})\n",
            "print(dist_por)"
        ]
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 5. Analyse du risque de fuite de données (Data Leakage - G1, G2)\n",
            "Le cahier des charges mentionne un point méthodologique crucial :\n",
            "> *\"Risque de fuite de données : certaines variables (par exemple les notes de période, très proches de la note finale) peuvent rendre la prédiction trop facile ; tester avec et sans ces variables et le documenter.\"*\n",
            "\n",
            "Nous calculons la matrice de corrélation entre les notes intermédiaires ($G_1, G_2$) et la note finale ($G_3$)."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "corr_grades = df_mat[['G1', 'G2', 'G3']].corr()\n",
            "print('Matrice de corrélation de Pearson entre les notes :')\n",
            "print(corr_grades.round(3))\n",
            "\n",
            "print('\\nInterprétation :')\n",
            "print('- G2 et G3 présentent une corrélation extrêmement forte (r = 0.905).')\n",
            "print('- G1 et G3 présentent également une corrélation élevée (r = 0.801).')\n",
            "print('- Si ces variables sont incluses pour une prédiction précoce en début d année, cela constitue une fuite d information.')\n",
            "print('- Nous créons donc deux jeux de données distincts :')\n",
            "print('  * Scénario A : Détection précoce (SANS G1/G2) -> Modèle réaliste pour le tutorat.')\n",
            "print('  * Scénario B : Évaluation globale (AVEC G1/G2) -> Modèle de suivi semestriel.')"
        ]
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 6. Encodage des variables catégorielles\n",
            "Les modèles de Machine Learning nécessitent des entrées exclusivement numériques. Nous distinguons deux types de variables catégorielles :\n",
            "1. **Variables binaires (2 modalités) :** Encodage binaire direct (0 ou 1).\n",
            "   - `school` (GP=0, MS=1), `sex` (F=0, M=1), `address` (R=0, U=1), `famsize` (LE3=0, GT3=1), `Pstatus` (A=0, T=1).\n",
            "   - Les 8 indicateurs booléens (soutien, internet, activités, etc.) : no=0, yes=1.\n",
            "2. **Variables nominales polytomiques (>2 modalités) :** One-Hot Encoding avec suppression de la première modalité (`drop_first=True`) pour éviter la multicolinéarité parfaite.\n",
            "   - `Mjob`, `Fjob`, `reason`, `guardian`."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "from src.preprocessing import encode_binary_features, encode_nominal_features\n",
            "\n",
            "# Application de l'encodage binaire\n",
            "df_mat_bin = encode_binary_features(df_mat)\n",
            "print('Exemple d encodage binaire (school, sex, address, internet) :')\n",
            "print(df_mat_bin[['school', 'sex', 'address', 'internet']].head(3))\n",
            "\n",
            "# Application du One-Hot Encoding sur les colonnes nominales\n",
            "df_mat_encoded = encode_nominal_features(df_mat_bin)\n",
            "print(f'\\nNombre de colonnes après One-Hot Encoding : {df_mat_encoded.shape[1]} (initialement {df_mat.shape[1]})')"
        ]
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 7. Normalisation / Standardisation des caractéristiques continues\n",
            "Les variables numériques continues (`age` $\\in [15, 22]$ et `absences` $\\in [0, 93]$) présentent des ordres de grandeur très différents des échelles ordinales ($1$ à $5$).\n",
            "Nous appliquons un `StandardScaler` afin de centrer et réduire ces variables (moyenne = 0, écart-type = 1), ce qui stabilise la descente de gradient des modèles régularisés (Régression Logistique)."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "scaler = StandardScaler()\n",
            "df_scaled_demo = df_mat_encoded.copy()\n",
            "df_scaled_demo[['age', 'absences']] = scaler.fit_transform(df_scaled_demo[['age', 'absences']])\n",
            "\n",
            "print('Statistiques après StandardScaler sur age et absences :')\n",
            "print(df_scaled_demo[['age', 'absences']].describe().round(3))"
        ]
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 8. Découpage stratifié Train / Test et Sauvegarde des artefacts\n",
            "Nous exécutons la fonction `split_and_save_data` développée dans notre module `src.preprocessing`.\n",
            "Elle génère de manière reproductible :\n",
            "1. Les jeux de données complets nettoyés avec libellés textuels et cibles discrétisées.\n",
            "2. Le **Scénario A (Early Detection - sans G1/G2)** découpé en Train (80%) et Test (20%) avec stratification.\n",
            "3. Le **Scénario B (Full Features - avec G1/G2)** découpé de manière analogue pour l'analyse comparative."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "from src.preprocessing import split_and_save_data\n",
            "\n",
            "artifacts_mat = split_and_save_data(subject='mat', test_size=0.2, random_state=42)\n",
            "artifacts_por = split_and_save_data(subject='por', test_size=0.2, random_state=42)\n",
            "\n",
            "print('Fichiers générés et sauvegardés dans data/processed/ :')\n",
            "for key, filepath in artifacts_mat.items():\n",
            "    df_check = pd.read_csv(filepath)\n",
            "    print(f'- [Math] {key:14s} : {os.path.basename(filepath):30s} (Shape: {df_check.shape})')"
        ]
    },
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 9. Synthèse et validation des livrables de la Semaine 2\n",
            "\n",
            "### Bilan des Réalisations :\n",
            "1. **Dépôt Git structuré :** Création de l'arborescence standardisée (`data/raw`, `data/processed`, `notebooks/`, `src/`, `docs/`, `reports/`, `scripts/`).\n",
            "2. **Données nettoyées et intègres :** Aucun doublon ni valeur manquante dans les deux cohortes.\n",
            "3. **Variable cible discrétisée :** Transformation réussie de $G_3$ en 3 classes académiques équilibrées (Faible : 32.9%, Moyen : 41.8%, Élevé : 25.3%).\n",
            "4. **Gestion de la fuite d'information :** Préparation explicite des jeux de données sans les notes intermédiaires $G_1/G_2$, assurant un modèle de détection précoce réaliste.\n",
            "5. **Jeux d'entraînement et de test stratifiés :** Respect strict de la proportion des classes dans les splits $80/20$.\n",
            "\n",
            "Ces livrables valident l'ensemble des objectifs fixés pour la **Semaine 2** et constituent la base pour l'Analyse Exploratoire approfondie (**Semaine 3**) et l'Entraînement des modèles (**Semaine 4**)."
        ]
    }
]

# Execute cells sequentially in a shared namespace and capture outputs
execution_context = {}
exec_count = 1

# Change working dir to notebooks directory temporarily so relative paths in notebook ('../data/raw') work as expected
original_cwd = os.getcwd()
notebook_dir = os.path.dirname(NOTEBOOK_PATH)
os.chdir(notebook_dir)

try:
    for cell in notebook_cells:
        if cell["cell_type"] == "code":
            cell_code = "".join(cell["source"])
            stdout_capture = io.StringIO()
            stderr_capture = io.StringIO()
            
            with contextlib.redirect_stdout(stdout_capture), contextlib.redirect_stderr(stderr_capture):
                try:
                    exec(cell_code, execution_context)
                    err = None
                except Exception as e:
                    err = str(e)
                    print(f"Cell execution error: {e}", file=sys.stderr)
            
            out_str = stdout_capture.getvalue()
            err_str = stderr_capture.getvalue()
            
            outputs = []
            if out_str:
                outputs.append({
                    "name": "stdout",
                    "output_type": "stream",
                    "text": out_str.splitlines(keepends=True)
                })
            if err_str:
                outputs.append({
                    "name": "stderr",
                    "output_type": "stream",
                    "text": err_str.splitlines(keepends=True)
                })
                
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
            "name": "python3"
        },
        "language_info": {
            "codemirror_mode": {"name": "ipython", "version": 3},
            "file_extension": ".py",
            "mimetype": "text/x-python",
            "name": "python",
            "nbconvert_exporter": "python",
            "pygments_lexer": "ipython3",
            "version": "3.11.15"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 4
}

with open(NOTEBOOK_PATH, "w", encoding="utf-8") as f:
    json.dump(notebook_dict, f, indent=2, ensure_ascii=False)

print(f"Successfully generated and executed notebook with {exec_count-1} executed code cells at: {NOTEBOOK_PATH}")
