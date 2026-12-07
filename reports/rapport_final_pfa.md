# RAPPORT FINAL DE PROJET DE FIN D'ANNÉE (PFA)
## Développement d'un Système de Prédiction des Performances Académiques par Machine Learning

**Établissement :** École Marocaine des Sciences de l'Ingénieur (EMSI)  
**Filière / Niveau :** Ingénierie DSIC — 5ème Année (2025–2026)  
**Étudiant :** Amchich El mehdi  
**Encadrante Académique :** Mme FARIS SOPHIA (`sophiafaris833@gmail.com`)  
**Durée du Projet :** 7 Semaines  

---

## RÉSUMÉ EXÉCUTIF

Ce projet vise à concevoir, évaluer et déployer une application web interactive basée sur l'apprentissage automatique supervisé (Machine Learning) afin d'estimer le niveau de performance académique d'un étudiant selon **trois classes** (**Faible**, **Moyen**, **Élevé**) à partir d'indicateurs simples de son parcours.

Entraîné sur le jeu de données public de référence *Student Performance* (UCI Machine Learning Repository, Cortez & Silva, 2008), le système met en évidence un enjeu méthodologique majeur : **la fuite de données (*Data Leakage*)** liée aux notes intermédiaires ($G_1, G_2$). Deux scénarios complémentaires ont donc été modélisés et comparés :
* **Scénario A — Détection Précoce (sans $G_1, G_2$) :** basé exclusivement sur le profil socio-éducatif, les antécédents d'échec et l'assiduité. La **Régression Logistique** régularisée est retenue (`Accuracy = 46.84%`, `F1-Macro = 0.4518`).
* **Scénario B — Suivi Semestriel (avec $G_1, G_2$) :** le **Gradient Boosting** atteint `Accuracy = 89.87%` et `F1-Macro = 0.9025`, démontrant l'impact prédominant de $G_2$ ($89.9\%$ d'importance relative).

L'ensemble est intégré dans une application web **Streamlit** ergonomique, réactive ($< 100\,\text{ms}$ d'inférence), dotée d'une validation stricte des entrées et d'un avertissement éthique rappelant le caractère purement indicatif des prédictions.

---

## CHAPITRE 1 : CADRAGE, PROBLÉMATIQUE ET SPÉCIFICATIONS (SEMAINE 1)

### 1.1 Problématique & Objectifs
> *Comment estimer de manière fiable le niveau de performance académique d'un étudiant à partir d'indicateurs simples, et quelles sont les limites de cette estimation ?*

Les objectifs spécifiques ($O_1$ à $O_8$) couvrent : la sélection du jeu de données ($O_1$), la préparation/nettoyage ($O_2$), l'analyse exploratoire ($O_3$), la modélisation supervisée ($O_4$), l'évaluation multi-métriques ($O_5$), la sélection argumentée du modèle ($O_6$), le développement d'une application web ($O_7$) et l'analyse critique des limites ($O_8$).

### 1.2 Architecture & Modélisation UML
L'architecture logicielle suit un découplage en 4 couches :
1. **Couche Données** (`data/raw/`, `data/processed/`, `src/data_loader.py`)
2. **Couche Métier & ML** (`src/preprocessing.py`, `src/modeling.py`, `src/evaluation.py`, `models/`)
3. **Couche Service & Validation** (`src/inference.py`)
4. **Couche Présentation** (`app.py` — Streamlit Multi-Pages)

Les diagrammes UML (Cas d'utilisation, Séquence, Activité, Composants) sont regroupés dans `docs/diagrammes.pdf` et `docs/uml_et_architecture.md`.

---

## CHAPITRE 2 : PRÉPARATION DES DONNÉES ET ANALYSE EXPLORATOIRE (SEMAINES 2 & 3)

### 2.1 Audit et Nettoyage des Données
* **Cohorte principale :** `student-mat.csv` ($395$ élèves, $33$ variables, séparateur `;`).
* **Cohorte secondaire :** `student-por.csv` ($649$ élèves, $33$ variables).
* **Intégrité :** $0$ valeur manquante, $0$ doublon.
* **Discrétisation de la cible ($G_3 \in [0, 20]$) :**
  - **Faible ($G_3 < 10$)** : $130$ élèves ($32.9\%$)
  - **Moyen ($10 \le G_3 \le 13$)** : $165$ élèves ($41.8\%$)
  - **Élevé ($G_3 \ge 14$)** : $100$ élèves ($25.3\%$)
  - Ratio de déséquilibre : $1.65\times$ en Mathématiques (équilibré) contre $3.55\times$ en Portugais.
* **Encodage & Normalisation :** Encodage binaire ($0/1$) pour $13$ variables, *One-Hot Encoding* (`drop_first=True`) pour $4$ variables nominales (`Mjob`, `Fjob`, `reason`, `guardian`), et découpage stratifié $80\% / 20\%$ ($316$ Train / $79$ Test, `random_state=42`).

### 2.2 Découvertes Clés de l'EDA
1. **Fuite de données ($G_1, G_2$) :** Corrélations linéaires de $r = +0.905$ ($G_2 \leftrightarrow G_3$) et $r = +0.801$ ($G_1 \leftrightarrow G_3$).
2. **Anomalie `G3 = 0` & rôle des absences :** $38$ étudiants ($9.6\%$) ont $G_3 = 0$ avec `absences = 0` (abandons / non-évalués). Hors ces $38$ cas, `absences` est négativement corrélée à $G_3$ ($r = -0.213$).
3. **Prédicteurs précoces déterminants :**
   - `failures` ($r = -0.360$) : $25.0\%$ de niveau *Faible* à $0$ échec, contre $52.0\%$ à $1$ échec et $82.4\%$ à $2$ échecs.
   - `higher` : $0.0\%$ de niveau *Élevé* chez les élèves ne visant pas d'études supérieures (`no`).
   - `Medu` ($r = +0.217$), `age` ($r = -0.162$), `goout` ($r = -0.133$), `studytime` ($r = +0.098$).

---

## CHAPITRE 3 : MODÉLISATION, ÉVALUATION ET SÉLECTION (SEMAINES 4 & 5)

### 3.1 Protocole Expérimental
Trois familles de modèles encapsulées dans des `Pipeline(StandardScaler, Classifier)` ont été optimisées par `GridSearchCV` avec **validation croisée stratifiée 5-fold** (`scoring='f1_macro'`).

### 3.2 Tableau Comparatif sur le Jeu de Test ($N = 79$)

| Scénario | Modèle | CV F1-Macro | Accuracy | Précision (Macro) | Rappel (Macro) | F1-Score (Macro) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **A (Sans G1/G2)** | **LogisticRegression** *(Retenu)* | 0.4935 | **0.4684** | 0.4582 | **0.4507** | **0.4518** |
| **A (Sans G1/G2)** | RandomForest | **0.5032** | **0.4684** | **0.4895** | 0.4442 | 0.4507 |
| **A (Sans G1/G2)** | GradientBoosting | 0.5023 | 0.4430 | 0.4451 | 0.4158 | 0.4100 |
| **B (Avec G1/G2)** | LogisticRegression | 0.8183 | 0.8608 | 0.8618 | 0.8676 | 0.8645 |
| **B (Avec G1/G2)** | RandomForest | 0.8624 | 0.8861 | 0.8925 | 0.8971 | 0.8933 |
| **B (Avec G1/G2)** | **GradientBoosting** *(Retenu)* | **0.8716** | **0.8987** | **0.9050** | **0.9006** | **0.9025** |

### 3.3 Justification du Modèle Retenu
* En **Scénario A (Détection Précoce)**, **LogisticRegression** (`C=5.0`) obtient le meilleur F1-Macro sur le jeu de test (`0.4518`) et la meilleure précision ex aequo (`0.4684`), tout en offrant une excellente interprétabilité des coefficients (`failures`, `schoolsup`, `higher`, `absences`, `Medu`) et une moindre sensibilité au surapprentissage sur $316$ observations.
* En **Scénario B (Suivi Semestriel)**, **GradientBoosting** domine l'ensemble des métriques (`Accuracy = 89.87%`, `F1-Macro = 0.9025`), mais l'analyse d'importance montre que $G_2$ concentre à elle seule **$89.9\%$** du poids décisionnel.

---

## CHAPITRE 4 : APPLICATION WEB ET TESTS (SEMAINE 6)

L'application web **Streamlit** (`app.py`) implémente 4 pages interactives :
1. **Accueil & Contexte** (avec avertissement déontologique permanent).
2. **Simulateur de Prédiction Individuelle** : formulaire structuré en 3 onglets, choix du scénario A ou B, validation stricte des entrées via `src/inference.py`, affichage du badge de classe, des probabilités par classe et des facteurs explicatifs du profil.
3. **Exploration des Données (EDA)** : statistiques et graphiques interactifs par cohorte.
4. **Synthèse & Comparatif Modèles** : métriques, matrices de confusion, importance des variables et limites.

Les **9 tests unitaires et d'intégration** (`tests/test_app_and_pipeline.py`) ont tous réussi en **1.342 s**, validant le rejet des entrées invalides et une latence d'inférence inférieure à **100 ms** (bien en deçà de la limite de $3\,\text{s}$).

---

## CHAPITRE 5 : ANALYSE CRITIQUE, LIMITES ET ÉTHIQUE (OBJECTIF O8 — SEMAINE 7)

1. **Taille réduite de l'échantillon :** $395$ élèves limitent la capacité des modèles complexes (Random Forest / Gradient Boosting) à généraliser sans notes intermédiaires.
2. **Biais géographique et temporel :** Données collectées en 2008 dans deux lycées portugais ; un ré-entraînement sur des données locales (ex. EMSI) est indispensable avant toute utilisation institutionnelle réelle.
3. **Limites de la prédiction précoce :** Un F1-Macro de $0.45$ sans $G_1/G_2$ démontre honnêtement que les facteurs socio-démographiques seuls ne suffisent pas à prédire avec certitude la note finale ; la motivation intrinsèque, le climat de classe et les événements personnels ne sont pas capturés dans le CSV.
4. **Biais de causalité inverse :** Des variables comme `schoolsup` apparaissent corrélées à des notes plus faibles car le soutien scolaire est attribué aux élèves déjà en difficulté.
5. **Garde-fous éthiques :** Le système est strictement conçu comme un outil **exploratoire et indicatif** d'aide à la décision pédagogique, et ne doit jamais servir à noter, sanctionner ou orienter de vrais étudiants.

---

## CONCLUSION GÉNÉRALE

Ce PFA a permis de mener un projet complet de Data Science de bout en bout, depuis l'analyse des besoins et la modélisation UML jusqu'au déploiement d'une application Streamlit testée et documentée. Il illustre concrètement l'importance de la rigueur méthodologique (détection du *Data Leakage*, validation croisée stratifiée, choix de métriques adaptées) et d'une réflexion éthique honnête sur les limites de l'intelligence artificielle appliquée à l'éducation.
