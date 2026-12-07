# GUIDE D'INSTALLATION ET D'UTILISATION
## Système de Prédiction des Performances Académiques par Machine Learning (PFA — EMSI)

---

## 1. PRÉREQUIS SYSTÈME
* **Système d'exploitation :** Windows 10/11, macOS ou Linux
* **Python :** Version **3.11** (ou supérieure)
* **Git** (optionnel pour cloner le dépôt)

---

## 2. INSTALLATION DE L'ENVIRONNEMENT

### Option A — Environnement déjà configuré (`.venv`)
Si vous travaillez directement dans le dossier `C:\Users\hp\Desktop\pfa`, l'environnement virtuel `.venv` contient déjà toutes les dépendances nécessaires.

### Option B — Installation depuis zéro
```powershell
# 1. Se placer dans le dossier du projet
cd C:\Users\hp\Desktop\pfa

# 2. Créer et activer l'environnement virtuel
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Installer les dépendances
pip install -r requirements.txt
```

---

## 3. EXÉCUTION DU PIPELINE COMPLET (DE BOUT EN BOUT)

Pour régénérer les données, les graphiques EDA, les modèles et lancer l'application :

```powershell
# 1. Télécharger les données brutes UCI (si absentes)
.\.venv\Scripts\python.exe scripts\download_data.py

# 2. Nettoyer, encoder et découper les données (Semaine 2)
.\.venv\Scripts\python.exe src\preprocessing.py

# 3. Générer les graphiques d'Analyse Exploratoire (Semaine 3)
.\.venv\Scripts\python.exe src\eda.py

# 4. Entraîner et optimiser les 3 modèles ML (Semaine 4)
.\.venv\Scripts\python.exe -m src.modeling

# 5. Évaluer, comparer et sauvegarder les meilleurs modèles (Semaine 5)
.\.venv\Scripts\python.exe -m src.evaluation

# 6. Exécuter les tests automatisés (Semaine 6)
.\.venv\Scripts\python.exe tests\test_app_and_pipeline.py
```

---

## 4. LANCEMENT DE L'APPLICATION WEB (STREAMLIT)

```powershell
.\.venv\Scripts\streamlit.exe run app.py
```
L'application s'ouvre automatiquement dans votre navigateur à l'adresse :  
**`http://localhost:8501`**

### Fonctionnalités disponibles dans l'interface :
1. **🏠 Accueil & Contexte** : Présentation du PFA, métriques clés et avertissement éthique.
2. **🔮 Prédiction Individuelle** : Saisie du profil étudiant (Scénario A sans $G_1/G_2$ ou Scénario B avec $G_1/G_2$), validation des champs, affichage du niveau estimé, des probabilités par classe et des facteurs d'influence.
3. **📊 Exploration des Données (EDA)** : Statistiques descriptives et graphiques sur les cohortes Mathématiques ($N=395$) et Portugais ($N=649$).
4. **📈 Synthèse & Comparatif Modèles** : Tableau comparatif des 5 métriques, matrices de confusion, importance des variables et analyse des limites.
