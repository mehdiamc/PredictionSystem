# RAPPORT DE TESTS ET VALIDATION — SEMAINE 6
## APPLICATION WEB STREAMLIT & PIPELINE D'INFÉRENCE
**Projet de Fin d'Année (PFA) — EMSI DSIC 5ème Année (2025/2026)**  
**Étudiant :** Amchich El mehdi | **Encadrante :** Mme FARIS SOPHIA  

---

## 1. PÉRIMÈTRE DES TESTS EXÉCUTÉS

Conformément aux critères de réussite du cahier des charges (`FICHE_SIGNALÉTIQUE.pdf`), les tests couvrent :
1. **Intégrité des données & Absence de fuite (`G1/G2`)** dans le scénario de détection précoce.
2. **Validation stricte des saisies utilisateur** (champs vides, valeurs négatives, valeurs hors plage, catégories inconnues).
3. **Persistance des artefacts entraînés** (`best_model_early.joblib`, `best_model_full.joblib`, `model_metadata.json`).
4. **Inférence de bout en bout & Contrainte de latence** ($< 3\,\text{secondes}$).
5. **Démarrage et disponibilité HTTP de l'application Streamlit (`app.py`)**.

---

## 2. RÉSULTATS DES TESTS AUTOMATISÉS (`tests/test_app_and_pipeline.py`)

Exécution via `.\.venv\Scripts\python.exe tests\test_app_and_pipeline.py` : **9 tests exécutés en 1.342 s — 9/9 RÉUSSIS (`OK`)**.

| # | Cas de test | Objectif vérifié | Statut |
| :---: | :--- | :--- | :---: |
| 1 | `test_raw_data_integrity` | Chargement CSV `;`, 395 lignes, 33 colonnes, 0 NaN, 0 doublon | **PASS ✅** |
| 2 | `test_grade_categorization_thresholds` | Seuils `< 10` (faible), `10–13.9` (moyen), `>= 14` (élevé) | **PASS ✅** |
| 3 | `test_no_data_leakage_in_early_features` | Absence totale de `G1`, `G2`, `G3` dans les features du Scénario A | **PASS ✅** |
| 4 | `test_validation_accepts_valid_student` | Acceptation d'un profil étudiant complet conforme | **PASS ✅** |
| 5 | `test_validation_rejects_empty_and_out_of_range` | Rejet explicite : dictionnaire vide, âge=10, absences=-3, Mjob invalide, G1=22 | **PASS ✅** |
| 6 | `test_model_artifacts_exist` | Présence de `best_model_early.joblib`, `best_model_full.joblib` et `model_metadata.json` | **PASS ✅** |
| 7 | `test_end_to_end_prediction_early_and_latency` | Prédiction Scénario A valide, somme des probabilités = 1.00, latence $< 3000\text{ ms}$ | **PASS ✅** |
| 8 | `test_end_to_end_prediction_full_scenario` | Prédiction Scénario B cohérente (G1=15, G2=16 $\rightarrow$ `Élevé`) | **PASS ✅** |
| 9 | `test_prediction_raises_on_invalid_input` | Levée d'une `ValueError` claire lorsque `failures = 99` | **PASS ✅** |

---

## 3. CRITÈRES D'ACCEPTATION DU CAHIER DES CHARGES

* [x] **Prédiction cohérente en moins de 3 secondes :** Vérifié (latence d'inférence mesurée $< 100\,\text{ms}$).
* [x] **Rejet des entrées invalides avec message clair :** Vérifié via `validate_student_input()` et affiché dans l'UI Streamlit par `st.error(...)`.
* [x] **Affichage du niveau prédit, des probabilités par classe et de l'avertissement indicatif :** Vérifié dans `app.py`.
* [x] **Stabilité de l'application :** Vérification syntaxique (`py_compile`) et test de démarrage du serveur Streamlit (`http://localhost:8501`).
