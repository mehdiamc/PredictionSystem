# Système de Prédiction des Performances Académiques par Machine Learning
## Projet de Fin d'Année (PFA) — EMSI 2026/2027

![Python](https://img.shields.io/badge/Python-3.11-blue.svg)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.9-orange.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.68-red.svg)
![Status](https://img.shields.io/badge/Status-All%207%20Weeks%20Completed-brightgreen.svg)
![Institution](https://img.shields.io/badge/EMSI-DSIC%205ème%20Année-purple.svg)

Ce projet consiste à concevoir, modéliser et développer une application d'intelligence artificielle (Machine Learning) permettant d'estimer de manière précoce et interprétable le niveau de performance académique d'un étudiant (**Faible**, **Moyen**, **Élevé**) à partir de son profil socio-éducatif, de ses habitudes de travail et de son assiduité.

---

## 👨‍🎓 Informations Générales & Encadrement
* **Établissement :** École Marocaine des Sciences de l'Ingénieur (EMSI)
* **Filière / Niveau :** Ingénierie DSIC — 5ème Année (2026/2027)
* **Étudiant :** Amchich El mehdi
* **Superviseur / Encadrante Académique :** Mme FARIS SOPHIA (sophiafaris833@gmail.com)
* **Durée du Projet :** 7 semaines

---

## 📅 État d'Avancement du Projet (Planning 7 Semaines)

| Semaine | Thématique & Tâches | Livrables Attendus | Statut |
| :---: | :--- | :--- | :---: |
| **S1** | **Analyse et spécification :** Étude du sujet, besoins fonctionnels/non-fonctionnels, choix du dataset, diagrammes UML, choix des technologies, maquettes UI, cahier des charges. | Cahier des charges validé, diagrammes UML, maquettes. | **Validé ✅** |
| **S2** | **Préparation des données :** Dépôt Git structuré, import du dataset UCI, audit de qualité, encodage catégoriel, discrétisation de la cible en 3 classes, gestion anti-fuite de données (G1/G2). | Jeux de données nettoyés, notebook exécuté, dépôt structuré. | **Validé ✅** |
| **S3** | **Analyse exploratoire (EDA) :** Statistiques descriptives, corrélations, visualisations graphiques, détection des facteurs d'influence et du déséquilibre. | Notebook d'EDA avec graphiques et interprétations. | **Validé ✅** |
| **S4** | **Entraînement des modèles :** Séparation train/test, régression logistique, Random Forest, Gradient Boosting, validation croisée 5-fold, GridSearchCV. | Modèles entraînés, notebook d'expérimentation. | **Validé ✅** |
| **S5** | **Évaluation et sélection :** Accuracy, précision, rappel, F1-score macro, matrices de confusion, feature importance, sauvegarde modèle. | Tableau comparatif, modèles sauvegardés (.joblib). | **Validé ✅** |
| **S6** | **Développement de l'application :** Interface Streamlit interactive, validation de saisie, probabilités par classe, explicabilité, tests unitaires. | Application web fonctionnelle de bout en bout, rapport de tests. | **Validé ✅** |
| **S7** | **Finalisation & Rapport :** Analyse des limites et éthique, guide d'installation, rapport PFA final, présentation PowerPoint de soutenance. | Rapport PFA complet, présentation PPT. | **Validé ✅** |

---

## 📁 Architecture du Répertoire

```text
pfa/
├── FICHE_SIGNALÉTIQUE.pdf              # Cahier des charges officiel de l'école (EMSI)
├── README.md                           # Documentation générale du projet
├── requirements.txt                    # Liste des dépendances Python versionnées
├── .gitignore                          # Fichiers et dossiers exclus du versionnement
│
├── data/                               # Données du projet
│   ├── raw/                            # Jeux de données bruts officiels (UCI ML)
│   │   ├── student-mat.csv             # Cohorte Mathématiques (395 lignes, 33 colonnes)
│   │   ├── student-por.csv             # Cohorte Portugais (649 lignes, 33 colonnes)
│   │   └── student.txt                 # Métadonnées et dictionnaire des variables
│   └── processed/                      # Données nettoyées et préparées pour le ML
│       ├── student_mat_cleaned.csv     # Données avec variable cible à 3 classes
│       ├── student_mat_early_features.csv # Scénario A (Sans G1/G2 - Anti-fuite)
│       ├── train_mat_early.csv         # Split d'entraînement stratifié (80%)
│       ├── test_mat_early.csv          # Split de test stratifié (20%)
│       └── ...
│
├── app.py                              # Application web Streamlit multi-pages (S6)
│
├── notebooks/                          # Notebooks Jupyter interactifs
│   ├── 01_data_preprocessing.ipynb     # Prétraitement complet exécuté et documenté (S2)
│   ├── 02_exploratory_data_analysis.ipynb # Notebook d'EDA avec graphiques embarqués (S3)
│   ├── 03_model_training_and_tuning.ipynb # Entraînement & GridSearchCV 5-fold (S4)
│   └── 04_model_evaluation_and_selection.ipynb # Évaluation 5 métriques & sélection (S5)
│
├── models/                             # Modèles entraînés et métadonnées (.joblib / .json)
│   ├── best_model_early.joblib         # Modèle retenu Scénario A (LogisticRegression)
│   ├── best_model_full.joblib          # Modèle retenu Scénario B (GradientBoosting)
│   └── model_metadata.json             # Métriques, variables et importances
│
├── src/                                # Code source Python modulaire
│   ├── __init__.py                     # Package initialization
│   ├── data_loader.py                  # Module de chargement, détection séparateur, audit
│   ├── preprocessing.py                # Pipeline de nettoyage, encodage, standardisation, split
│   ├── eda.py                          # Statistiques descriptives, déséquilibre et graphiques EDA
│   ├── modeling.py                     # Entraînement & GridSearchCV (LogReg, RF, GB)
│   ├── evaluation.py                   # 5 métriques, matrices de confusion, importance variables
│   └── inference.py                    # Validation stricte des saisies & moteur d'inférence
│
├── tests/                              # Tests unitaires et d'intégration
│   └── test_app_and_pipeline.py        # 9 tests automatisés (validation, inférence, latence)
│
├── docs/                               # Documents de spécification et conception
│   ├── cahier_des_charges_semaine1.md  # Cahier des charges et spécifications détaillées (S1)
│   ├── uml_et_architecture.md          # Diagrammes UML (Cas d'utilisation, Séquence, Pipeline)
│   ├── diagrammes.html                 # Rendu HTML interactif des diagrammes
│   ├── diagrammes.pdf                  # Export PDF des diagrammes UML & Architecture
│   ├── maquettes_interface.md          # Maquettes graphiques et wireframes de l'application
│   └── guide_installation.md           # Guide d'installation et d'utilisation (S7)
│
├── reports/                            # Rapports techniques, figures et soutenance
│   ├── figures/                        # 8 planches graphiques haute résolution (EDA & ML)
│   ├── comparatif_modeles.csv          # Tableau comparatif complet des modèles
│   ├── rapport_semaine2_preparation_donnees.md
│   ├── rapport_semaine3_eda.md
│   ├── rapport_tests_semaine6.md       # Rapport de tests automatisés (S6)
│   ├── rapport_final_pfa.md            # Rapport technique final du PFA (S7)
│   └── presentation_soutenance_pfa.pptx # Présentation PowerPoint de soutenance (S7)
│
└── scripts/                            # Scripts utilitaires
    ├── download_data.py                # Téléchargement automatisé des datasets UCI
    ├── build_and_execute_notebook.py   # Générateur et exécuteur du notebook S2
    └── build_and_execute_eda_notebook.py # Générateur et exécuteur du notebook EDA S3
```

---

## 🚀 Installation et Prise en Main

### 1. Cloner ou ouvrir le projet
```bash
git clone <url-du-depot>
cd pfa
```

### 2. Créer un environnement virtuel Python
```bash
# Avec uv (recommandé pour la rapidité)
uv venv .venv --python 3.11
source .venv/bin/activate        # Linux/macOS
.venv\Scripts\activate           # Windows

# Ou avec le module standard venv
python -m venv .venv
.venv\Scripts\activate
```

### 3. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 4. Télécharger les données et exécuter le pipeline de prétraitement
```bash
python scripts/download_data.py
python src/preprocessing.py
```

### 5. Consulter le Notebook de Prétraitement
Ouvrir `notebooks/01_data_preprocessing.ipynb` directement dans VS Code ou lancer Jupyter :
```bash
jupyter notebook notebooks/01_data_preprocessing.ipynb
```

---

## 🎯 Synthèse des Réalisations Semaines 1 & 2

### Semaine 1 — Analyse & Spécification
* **Cahier des charges exhaustif :** Définition des besoins fonctionnels (BF1 à BF8) et non-fonctionnels (BNF1 à BNF7, dont un temps de réponse $< 3\text{s}$).
* **Choix justifié du dataset :** Sélection du dataset reconnu mondialement *Student Performance* (UCI ML, Cortez & Silva, 2008), 33 attributs.
* **Modélisation UML complète :**
  - Diagramme de Cas d'Utilisation (acteurs Étudiant, Enseignant, Data Scientist).
  - Diagramme de Séquence (requête de prédiction, validation, inférence, probabilités, explicabilité).
  - Diagramme d'Activité (pipeline de transformation de bout en bout).
  - Diagramme de Composants (architecture en 4 couches modulaires).
* **Maquettes d'interface :** Wireframes structurés pour les 4 pages de la future application Streamlit.

### Semaine 2 — Préparation des Données
* **Structure de projet professionnelle :** Mise en place d'un dépôt Git structuré avec code source modulaire dans `src/`.
* **Qualité des données validée :** Aucune valeur manquante ni doublon.
* **Variable cible à 3 classes discrétisée :**
  - **Faible :** Note finale $G_3 < 10/20$ ($32.9\%$).
  - **Moyen :** $10 \le G_3 < 14/20$ ($41.8\%$).
  - **Élevé :** $G_3 \ge 14/20$ ($25.3\%$).
* **Gestion du risque de fuite de données (*Data Leakage*) :**
  - Mise en évidence de la très forte corrélation entre les notes semestrielles ($G_1, G_2$) et $G_3$ ($r=0.905$ pour $G_2$).
  - Création de deux pipelines étanches : **Scénario A (Early Detection sans G1/G2)** et **Scénario B (Full Features avec G1/G2)**.
* **Encodage & Normalisation :** Encodage binaire (0/1), One-Hot Encoding (`drop_first=True`) et standardisation continue (`StandardScaler`).
* **Notebook Jupyter exécuté :** `notebooks/01_data_preprocessing.ipynb` généré avec l'ensemble des outputs et statistiques intégrés.

---

## 🛠️ Socle DevOps complet (9 TP réunis dans ce projet)

En plus du PFA d'origine, ce dépôt intègre toute la chaîne DevOps :

| TP | Emplacement dans le projet |
| --- | --- |
| **Git & Azure Repos (branches, PR)** | `.gitignore`, `docs/workflow_git_et_pr.md` |
| **Trello & Confluence** | `docs/trello_confluence/kit_trello.md`, `kit_confluence.md` |
| **Dockerfile optimisé & Docker Hub** | `Dockerfile` (multi-stage, non-root, cache, healthcheck), `.dockerignore` |
| **Docker Compose** | `compose.yaml`, `proxy/default.conf`, `db/init.sql`, `.env.example` |
| **CI/CD GitHub Actions** | `.github/workflows/ci.yml` (matrice OS×Python, couverture, recette, Docker Hub, release) |
| **CI/CD Azure Pipelines** | `azure-pipelines.yml` (équivalent multi-stages) |
| **Terraform (IaC)** | `infra/` (`versions.tf`, `variables.tf`, `main.tf`, `outputs.tf`, module `data_services`, workspaces) |
| **Guide de présentation PDF** | `GUIDE_PRESENTATION_DEVOPS.pdf` |

### Démarrer toute la stack en 3 commandes (Docker Compose)
```bash
cp .env.example .env
# Modifier POSTGRES_PASSWORD et DOCKERHUB_USER si besoin dans .env
docker compose up -d --build
```
- Application (via Nginx) : `http://localhost:8000` (le port `8501` interne n'est pas exposé).
- Adminer (profil optionnel) : `docker compose --profile outils up -d` → `http://localhost:8080`.
- Mise à l'échelle : `docker compose up -d --scale app=2 && docker compose restart proxy`.

### Lancer les tests et la couverture en local
```bash
pip install -r requirements.txt -r requirements-dev.txt
pytest --cov=src --cov-report=term-missing
ruff check src/history_store.py tests/test_history_store.py
```

### Déployer avec Terraform (workspaces `dev`, `recette`, `prod`)
```bash
cd infra
export TF_VAR_db_password='Un-Mot-De-Passe-Solide'
terraform init && terraform plan && terraform apply
```
