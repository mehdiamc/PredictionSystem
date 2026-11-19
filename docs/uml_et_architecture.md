# MODÉLISATION UML ET ARCHITECTURE LOGICIELLE
## PROJET DE FIN D'ANNÉE (PFA) — EMSI 2025/2026
**Livrable :** Semaine 1 — Spécification & Conception UML  
**Auteur :** Amchich El mehdi (DSIC — 5ème Année)  
**Encadrante :** Mme FARIS SOPHIA  

---

## 1. DIAGRAMME DE CAS D'UTILISATION (USE CASE DIAGRAM)

Le diagramme de cas d'utilisation formalise les interactions entre les utilisateurs cibles et le système de prédiction académique.

### 1.1 Acteurs du Système
1. **Étudiant / Utilisateur :** Consulte les informations du projet, saisit son profil académique et comportemental, visualise son niveau de performance estimé et les conseils indicatifs.
2. **Conseiller Pédagogique / Enseignant :** Saisit les informations d'un étudiant ou d'une cohorte pour identifier les profils en risque d'échec précoce, analyse l'importance des variables contributives (absences, échecs passés, temps d'étude) et oriente les actions de soutien.
3. **Data Scientist / Développeur :** Gère le cycle de vie du modèle : ingestion des données, ré-entraînement, validation croisée, comparaison des métriques et export des artefacts.

### 1.2 Diagramme Mermaid

```mermaid
flowchart TD
    subgraph Acteurs
        User(["👤 Étudiant / Utilisateur"])
        Prof(["👨‍🏫 Conseiller Pédagogique / Enseignant"])
        Admin(["💻 Data Scientist / Développeur"])
    end

    subgraph "Application de Prédiction des Performances Académiques"
        UC1["UC1 : Consulter la présentation et l'avertissement éthique"]
        UC2["UC2 : Saisir les indicateurs d'un profil étudiant"]
        UC3["UC3 : Valider les plages et formats de saisie"]
        UC4["UC4 : Obtenir la prédiction de performance (Faible/Moyen/Élevé)"]
        UC5["UC5 : Visualiser les probabilités par classe"]
        UC6["UC6 : Consulter l'importance des variables explicatives"]
        UC7["UC7 : Explorer les données et statistiques descriptives (EDA)"]
        UC8["UC8 : Comparer les performances des modèles ML"]
        UC9["UC9 : Entraîner et ré-exporter les modèles entraînés"]
    end

    User --> UC1
    User --> UC2
    User --> UC4
    User --> UC5

    Prof --> UC1
    Prof --> UC2
    Prof --> UC4
    Prof --> UC5
    Prof --> UC6
    Prof --> UC7

    Admin --> UC7
    Admin --> UC8
    Admin --> UC9

    UC2 -.->|include| UC3
    UC4 -.->|include| UC5
    UC4 -.->|extend| UC6
```

---

## 2. DIAGRAMME DE SÉQUENCE (SEQUENCE DIAGRAM)

Ce diagramme décrit la chronologie des échanges lors d'une requête de prédiction utilisateur à travers l'application Streamlit.

```mermaid
sequenceDiagram
    autonumber
    actor U as Utilisateur / Enseignant
    participant UI as Interface Streamlit
    participant Val as Validateur de Saisie
    participant Pre as Pipeline Preprocessing
    participant Model as Modèle ML (Scikit-Learn)
    participant Exp as Moteur d'Explicabilité

    U->>UI: Renseigne les champs (âge, absences, étude, échecs, famille...)
    U->>UI: Clique sur "Prédire la Performance"
    
    UI->>Val: Valider les données du formulaire
    alt Données invalides (champ manquant ou hors plage)
        Val-->>UI: Erreur de validation (ex: absences < 0 ou âge hors [15-22])
        UI-->>U: Affiche un message d'alerte rouge explicite
    else Données conformes
        Val-->>UI: Données validées avec succès
        UI->>Pre: Transmettre le dictionnaire d'entrée
        Pre->>Pre: Encodage binaire (sex, address, internet...)
        Pre->>Pre: One-Hot Encoding (Mjob, Fjob, reason, guardian)
        Pre->>Pre: Standardisation continue (age, absences)
        Pre-->>UI: Vecteur de features prêt (1 x N_features)
        
        UI->>Model: predict(X_vector) & predict_proba(X_vector)
        Model-->>UI: Renvoie la classe {Faible/Moyen/Élevé} et le tableau des probabilités
        
        UI->>Exp: get_feature_contributions(X_vector)
        Exp-->>UI: Principaux facteurs d'impact (positives / négatives)
        
        UI-->>U: Affiche le résultat (< 3 sec) :
        Note over UI,U: - Badge de niveau (couleur contextuelle)<br/>- Barres de probabilités par classe<br/>- Facteurs d'influence clés<br/>- Message déontologique
    end
```

---

## 3. DIAGRAMME D'ACTIVITÉ (ACTIVITY DIAGRAM) — PIPELINE DE DONNÉES

Le diagramme d'activité illustre le flux séquentiel des traitements de données réalisés au cours de la Semaine 2.

```mermaid
stateDiagram-v2
    [*] --> ChargementBrut : Import des fichiers CSV (student-mat / student-por)
    ChargementBrut --> AuditQualite : Contrôle délimiteur (;) et encodage UTF-8
    
    AuditQualite --> DetectionValeursManquantes : Vérification isnull().sum()
    DetectionValeursManquantes --> TraitementDoublons : Détection et suppression des doublons
    
    TraitementDoublons --> DiscretisationCible : Note finale G3 -> 3 classes
    note right of DiscretisationCible
        G3 < 10   => Faible
        10 <= G3 < 14 => Moyen
        G3 >= 14  => Élevé
    end note
    
    DiscretisationCible --> GestionFuiteDonnees : Choix du scénario prédictif
    
    state GestionFuiteDonnees {
        [*] --> ScenarioEarly : Scénario A (Exclusion G1 et G2)
        [*] --> ScenarioFull : Scénario B (Inclusion G1 et G2)
    }
    
    GestionFuiteDonnees --> EncodageCategoriel : Binaire (0/1) + One-Hot Encoding
    EncodageCategoriel --> Normalisation : StandardScaler sur variables continues
    Normalisation --> DecoupageStratifie : Train/Test Split (80% / 20%, stratify=y)
    DecoupageStratifie --> SauvegardeArtefacts : Export CSV dans data/processed/
    SauvegardeArtefacts --> [*]
```

---

## 4. DIAGRAMME DE COMPOSANTS ET ARCHITECTURE LOGICIELLE

L'architecture suit une organisation en couches modulaires assurant un découplage strict entre les données, la logique métier / algorithmique et la présentation.

```mermaid
flowchart TD
    subgraph DataLayer["1. Couche Données (Data Layer)"]
        CSV_RAW["data/raw/<br/>student-mat.csv<br/>student-por.csv"]
        CSV_PROC["data/processed/<br/>student_cleaned.csv<br/>train_early.csv / test_early.csv"]
        LOADER["src/data_loader.py<br/>(Chargement, Détection séparateur, Audit)"]
    end

    subgraph CoreML["2. Couche Métier & ML (Core Machine Learning Layer)"]
        PREPROC["src/preprocessing.py<br/>(Nettoyage, Encodage, Standardisation, Split)"]
        MODELS["models/<br/>logistic_regression.joblib<br/>random_forest.joblib"]
        EVAL["src/evaluation.py<br/>(Accuracy, F1-macro, Confusion Matrix)"]
    end

    subgraph ServiceLayer["3. Couche Contrôle & Validation (Service Layer)"]
        INPUT_VAL["Validateur de Formulaire<br/>(Vérification des types et bornes)"]
        INFERENCE["Moteur d'Inférence<br/>(Pipeline Sklearn, Probabilités, Explicabilité)"]
    end

    subgraph PresentationLayer["4. Couche Présentation (Streamlit UI Layer)"]
        APP["app.py (Streamlit Multi-Pages)"]
        P_HOME["Page Accueil & Contexte"]
        P_PRED["Page Prédiction Individuelle"]
        P_EDA["Page Exploration Graphique (EDA)"]
        P_MODEL["Page Comparatif Modèles"]
    end

    CSV_RAW --> LOADER
    LOADER --> PREPROC
    PREPROC --> CSV_PROC
    CSV_PROC --> CoreML
    CoreML --> MODELS
    MODELS --> INFERENCE
    
    APP --> P_HOME
    APP --> P_PRED
    APP --> P_EDA
    APP --> P_MODEL
    
    P_PRED --> INPUT_VAL
    INPUT_VAL --> INFERENCE
    INFERENCE --> P_PRED
```

### 4.1 Description des Couches
1. **Couche Données :** Assure la persistance, l'accès sécurisé et la validation d'intégrité des données brutes et nettoyées.
2. **Couche Métier & ML :** Encapsule l'intelligence statistique, les pipelines de prétraitement, les modèles prédictifs sérialisés (`joblib`) et les métriques d'évaluation.
3. **Couche Service & Validation :** Intermédiaire garantissant qu'aucune donnée invalide n'atteint le modèle, tout en formatant les prédictions et probabilités pour l'affichage.
4. **Couche Présentation :** Interface utilisateur Streamlit fluide, réactive et pédagogique, accessible via n'importe quel navigateur web.
