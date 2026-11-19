# CAHIER DES CHARGES ET SPÉCIFICATIONS TECHNIQUES
## PROJET DE FIN D'ANNÉE (PFA) — 2025/2026
**Filière :** DSIC — 5ème Année  
**Établissement :** École Marocaine des Sciences de l'Ingénieur (EMSI)  
**Étudiant :** Amchich El mehdi  
**Superviseur / Encadrante :** Mme FARIS SOPHIA (sophiafaris833@gmail.com)  
**Intitulé du projet :** Développement d'un système de prédiction des performances académiques par Machine Learning  
**Livrable :** Semaine 1 — Analyse et spécification

---

## 1. CONTEXTE ET PRÉSENTATION GÉNÉRALE

### 1.1 Contexte du Projet
Dans l'enseignement supérieur et secondaire, la réussite académique des apprenants constitue un indicateur fondamental de performance institutionnelle et pédagogique. Cependant, les établissements collectent régulièrement une multitude de données administratives, démographiques, sociales et comportementales (assiduité, temps de travail personnel, antécédents d'échec, contexte familial, consommation de substances) qui demeurent la plupart du temps sous-exploitées.

L'apprentissage automatique supervisé (Machine Learning) offre des perspectives concrètes pour identifier de manière précoce les profils d'étudiants en situation de vulnérabilité académique. L'objectif est de permettre la mise en œuvre de dispositifs d'accompagnement ciblés (tutorat, soutien pédagogique, aménagement de charge de travail) bien avant les examens finaux.

### 1.2 Problématique
> **Comment estimer de manière fiable et interprétable le niveau de performance académique d'un étudiant à partir d'indicateurs simples (socio-démographiques, habitudes d'étude, assiduité), et quelles sont les limites méthodologiques et éthiques de cette prédiction ?**

### 1.3 Périmètre du Projet
* **Périmètre Inclus :**
  - Sélection, audit de qualité et nettoyage d'un jeu de données public certifié.
  - Analyse exploratoire détaillée (distributions, corrélations, détection de biais et de déséquilibres).
  - Transformation de la note finale continue en variable cible multiclasse à 3 niveaux : **Faible**, **Moyen**, **Élevé**.
  - Traitement strict du risque de fuite d'information (*Data Leakage*) lié aux notes intermédiaires ($G_1, G_2$).
  - Entraînement, optimisation et validation croisée d'au moins deux modèles de classification supervisée.
  - Évaluation multicritère rigoureuse ($Accuracy$, $Précision$, $Rappel$, $F_1\text{-score macro}$, Matrice de confusion).
  - Interprétation des prédictions (Feature Importance / importance des variables).
  - Développement d'une interface web interactive (Streamlit) dotée de contrôles d'intégrité des saisies.
  - Restitution d'un avis indicatif accompagné des probabilités d'appartenance à chaque classe.
* **Périmètre Exclus (Hors Périmètre) :**
  - Collecte intrusive de données réelles nominatives auprès d'étudiants sans consentement RGPD/CNDP.
  - Authentification complexe et multi-tenancy.
  - Déploiement en cluster haute disponibilité / grande échelle.
  - Prise de décision automatique de sanction, d'exclusion ou d'orientation contraignante envers des étudiants.

---

## 2. OBJECTIFS DU PROJET

| Identifiant | Intitulé | Description détaillée |
| :--- | :--- | :--- |
| **O1 — Données** | Sélection du jeu de données | Auditer et valider le jeu de données public *Student Performance* (UCI ML Repository, Cortez & Silva 2008). |
| **O2 — Préparation** | Nettoyage & Feature Engineering | Détecter les valeurs manquantes, supprimer les doublons, discrétiser la note finale $G_3$, encoder les variables catégorielles et standardiser. |
| **O3 — Analyse Exploratoire** | EDA & Diagnostic statistique | Analyser les corrélations, la répartition des classes cibles et l'impact des variables socio-éducatives. |
| **O4 — Modélisation** | Entraînement supervisé | Implémenter et entraîner au minimum deux familles d'algorithmes (modèle linéaire régularisé type Régression Logistique et modèle ensembliste type Random Forest). |
| **O5 — Évaluation** | Benchmark quantitatif | Comparer les modèles à l'aide de l'Accuracy, du Rappel, de la Précision, du F1-score macro et de la matrice de confusion. |
| **O6 — Sélection & Explicabilité** | Choix du modèle retenu | Justifier le modèle optimal et extraire l'importance des variables contributives pour assurer la transparence pédagogique. |
| **O7 — Interface Utilisateur** | Application Web interactive | Concevoir une interface moderne (Streamlit) permettant la saisie d'un profil étudiant, la validation des plages de données et le rendu prédictif temps réel. |
| **O8 — Analyse Critique** | Limites & Éthique | Rédiger une analyse critique des biais potentiels, de la représentativité de l'échantillon et formuler les garde-fous éthiques. |

---

## 3. SPÉCIFICATION DES BESOINS

### 3.1 Besoins Fonctionnels (BF)

```mermaid
flowchart LR
    BF1["BF1: Ingestion & Nettoyage"] --> BF2["BF2: Discrétisation de la Cible (3 classes)"]
    BF2 --> BF3["BF3: Gestion Anti-Fuite (G1/G2)"]
    BF3 --> BF4["BF4: Analyse Exploratoire (EDA)"]
    BF4 --> BF5["BF5: Entraînement & Benchmark ML"]
    BF5 --> BF6["BF6: Formulaire de Saisie & Validation"]
    BF6 --> BF7["BF7: Moteur d'Inférence & Probabilités"]
    BF7 --> BF8["BF8: Restitution & Explicabilité"]
```

* **BF1 — Ingestion et validation des données brutes :** Le système doit être capable de charger automatiquement les données tabulaires CSV, de valider les délimiteurs (virgule ou point-virgule) et de vérifier la cohérence des colonnes.
* **BF2 — Discrétisation académique de la note finale :** Le système doit transformer la note finale continue $G_3 \in [0, 20]$ en trois classes qualitatives :
  - **Faible :** $G_3 < 10/20$ (Échec, ajournement, non validation).
  - **Moyen :** $10 \le G_3 < 14/20$ (Mention Passable / Assez Bien, niveau moyen validé).
  - **Élevé :** $G_3 \ge 14/20$ (Mention Bien / Très Bien, excellence académique).
* **BF3 — Isolation anti-fuite de données (*Data Leakage Mitigation*) :** Le système doit proposer deux scénarios distincts :
  - *Scénario Détection Précoce (Recommandé) :* Exclusion des notes intermédiaires $G_1$ et $G_2$ afin de baser la prédiction exclusivement sur le profil socio-démographique, l'assiduité et les antécédents scolaires.
  - *Scénario Suivi en Cours d'Année :* Inclusion de $G_1$ et $G_2$ à des fins comparatives et d'évaluation d'impact.
* **BF4 — Analyse exploratoire des données :** L'application doit générer des visualisations descriptives : répartition des classes cibles, corrélations bivariées, distributions selon le temps d'étude, les absences et les échecs antérieurs.
* **BF5 — Entraînement et comparaison de modèles :** Le pipeline doit exécuter une validation croisée stratifiée ($k\text{-fold} = 5$), ajuster les hyperparamètres (GridSearch) et générer un tableau comparatif multi-métriques.
* **BF6 — Saisie interactive et validation stricte :** L'interface doit proposer un formulaire structuré par catégorie d'indicateurs (Académique, Social, Habitudes de vie). Tout champ vide ou valeur hors intervalle (ex: âge $< 15$ ou $> 25$, absences négatives) doit déclencher un message d'erreur explicite sans faire planter l'application.
* **BF7 — Restitution probabiliste :** L'inférence doit renvoyer la classe prédite assortie du vecteur des probabilités conditionnelles :
  $$\{P(\text{Faible}), P(\text{Moyen}), P(\text{Élevé})\}$$
* **BF8 — Explicabilité pédagogique :** Le système doit afficher les caractéristiques ayant pesé le plus lourd dans la prédiction (Feature Importance) afin que l'enseignant comprenne les leviers d'amélioration possibles.

---

### 3.2 Besoins Non Fonctionnels (BNF)

* **BNF1 — Performance et Temps de Réponse :** Le temps d'inférence pour la prédiction d'un profil étudiant doit être inférieur à **3 secondes** à compter de la soumission du formulaire.
* **BNF2 — Robustesse et Tolérance aux Pannes :** L'application ne doit en aucun cas lever d'exception non gérée. Les valeurs manquantes ou inattendues doivent être assainies par des valeurs de repli (médiane/mode) ou rejetées avant inférence.
* **BNF3 — Ergonomie et Utilisabilité :** L'interface web doit être épurée, intuitive, responsive, et utilisable par un personnel pédagogique sans compétences en programmation.
* **BNF4 — Reproductibilité Scientifique :** Toutes les opérations d'échantillonnage, de découpage d'apprentissage ($train/test$) et d'entraînement des modèles doivent être fixées avec une graine aléatoire (*seed* = 42).
* **BNF5 — Modularité du Code :** Le code source doit respecter les principes SOLID, être découpé en modules distincts (`src/data_loader.py`, `src/preprocessing.py`, etc.) et prêt pour l'intégration continue.
* **BNF6 — Éthique et Confidentialité :** Affichage d'un encadré obligatoire rappelant que la prédiction est purement indicative, qu'aucun jugement de valeur n'est porté sur l'étudiant et qu'elle ne saurait remplacer l'évaluation humaine.

---

## 4. ÉTUDE ET JUSTIFICATION DU JEU DE DONNÉES

### 4.1 Comparatif des Jeux de Données Candidats

| Critère d'évaluation | Dataset 1 : Student Performance (UCI ML - Cortez & Silva 2008) | Dataset 2 : Students Performance in Exams (Kaggle) |
| :--- | :--- | :--- |
| **Origine & Reconnaissance** | Université du Minho (Portugal), publié dans Elsevier / IADIS. Référence mondiale en Educational Data Mining. | Synthétique / Kaggle public. Origine universitaire non formalisée. |
| **Volume & Sujets** | Deux cohortes distinctes : Mathématiques ($n=395$) et Langue Portugaise ($n=649$). Total : 1044 observations. | 1000 observations synthétiques. |
| **Richesse des Variables** | **33 variables complètes :** démographie, éducation des parents, temps de trajet, temps d'étude, échecs passés, soutien scolaire, vie de famille, sorties, alcool semaine/weekend, santé, absences, notes $G_1, G_2, G_3$. | 8 variables simples (sexe, ethnicité, niveau d'étude des parents, repas, préparation aux tests, 3 scores). |
| **Adéquation Pédagogique** | Permet une modélisation multidimensionnelle réaliste et l'analyse du risque de fuite de données ($G_1, G_2$). | Trop simpliste, variables limitées, risque de prédiction artificielle. |
| **Décision** | **RETENU COMME DATASET DE RÉFÉRENCE** | Écarté (utilisé uniquement à titre de comparaison éventuelle). |

### 4.2 Découpage des Classes Cibles et Justification Académique

Le système de notation standardisé marocain et français (en vigueur à l'EMSI) s'échelonne de $0$ à $20$ :
1. **Classe "Faible" ($G_3 < 10/20$) :**
   - *Signification :* Note inférieure au seuil de validation du module. L'étudiant est en situation de rattrapage ou de non validation.
   - *Intérêt décisionnel :* Détection prioritaire pour déclencher un tutorat de renfort et prévenir le décrochage.
2. **Classe "Moyen" ($10 \le G_3 \le 13/20$) :**
   - *Signification :* Mention Passable ou Assez Bien. L'étudiant valide les crédits académiques mais dispose d'une marge de progression.
3. **Classe "Élevé" ($G_3 \ge 14/20$) :**
   - *Signification :* Mention Bien ou Très Bien. L'étudiant démontre une excellente maîtrise des compétences requises.

---

## 5. CHOIX ET JUSTIFICATION DE LA PILE TECHNOLOGIQUE

```mermaid
flowchart TD
    subgraph Language["Environnement & Langage"]
        PY["Python 3.11 (Typage, Rapidité, Écosystème IA)"]
    end
    subgraph Data["Manipulation & Nettoyage"]
        PD["Pandas 3.x (Manipulation tabulaire)"]
        NP["NumPy 2.x (Calcul vectoriel)"]
    end
    subgraph ML["Modélisation & Évaluation"]
        SK["Scikit-Learn 1.9 (Pipelines, Classifieurs, Métriques)"]
        SC["SciPy 1.17 (Statistiques & Optimisation)"]
    end
    subgraph Viz["Visualisation & Interface"]
        MP["Matplotlib / Seaborn (Graphiques statistiques)"]
        ST["Streamlit 1.x (Application Web réactive & interactive)"]
    end
    subgraph Ops["Versionnement & Qualité"]
        GIT["Git / GitHub (Suivi de version & Branches)"]
        UV["uv (Gestionnaire de paquets ultra-rapide)"]
    end
    
    Language --> Data
    Data --> ML
    ML --> Viz
    Ops -.-> Language
```

1. **Python 3.11 :** Langage de prédilection en Machine Learning et Data Science, combinant clarté syntaxique, écosystème mature et performances d'exécution optimisées.
2. **Pandas & NumPy :** Bibliothèques standard pour le chargement, la manipulation de dataframes, la vectorisation et l'ingénierie des caractéristiques.
3. **Scikit-Learn :** Cadre unifié et robuste fournissant des implémentations éprouvées pour la normalisation (`StandardScaler`), l'échantillonnage stratifié (`train_test_split`), les algorithmes supervisés (`LogisticRegression`, `RandomForestClassifier`), la recherche d'hyperparamètres (`GridSearchCV`) et le calcul des matrices de confusion.
4. **Matplotlib & Seaborn :** Outils de référence pour les tracés statistiques d'EDA (histogrammes, diagrammes en boîte, matrices de corrélation thermiques).
5. **Streamlit :** Framework web moderne en Python permettant de transformer des scripts de données en applications interactives en quelques lignes, avec gestion d'état réactive, widgets de formulaire et rendu visuel immédiat.
6. **Git & GitHub :** Gestion des versions, traçabilité des livrables hebdomadaires et respect des bonnes pratiques de génie logiciel.

---

## 6. MATRICE DES RISQUES ET STRATÉGIES DE MITIGATION

| Risque identifié | Niveau d'impact | Probabilité | Mesure de mitigation retenue |
| :--- | :--- | :--- | :--- |
| **Fuite de données (*Data Leakage*)** via les notes $G_1, G_2$ | Élevé | Élevée | Séparation stricte de deux pipelines de modélisation : Scénario A (sans $G_1/G_2$, orienté détection précoce) et Scénario B (avec $G_1/G_2$). Documentation des écarts de score. |
| **Déséquilibre potentiel des classes** | Moyen | Moyenne | Stratification lors du découpage $train/test$, calcul du F1-score macro (pondérant équitablement chaque classe) et réglage possible du paramètre `class_weight='balanced'`. |
| **Surapprentissage (*Overfitting*)** | Élevé | Moyenne | Utilisation de la validation croisée $k\text{-fold} = 5$, régularisation L2/L1 sur la régression logistique, limitation de la profondeur maximale (`max_depth`) des arbres Random Forest. |
| **Valeurs invalides saisies par l'utilisateur** | Moyen | Élevée | Validation côté frontend (widgets à plages contraintes : sliders, dropdowns numériques) et validation côté backend par assertion des types et bornes. |
| **Respect du calendrier (7 semaines)** | Élevé | Faible | Découpage rigoureux par semaine avec livrables validés à chaque étape conformément au cahier des charges de l'EMSI. |
