# RAPPORT TECHNIQUE D'ÉTAPE — SEMAINE 2
## PRÉPARATION, NETTOYAGE ET STRUCTURATION DES DONNÉES
**Filière :** Ingénierie DSIC — 5ème Année (2025/2026)  
**Établissement :** École Marocaine des Sciences de l'Ingénieur (EMSI)  
**Étudiant :** Amchich El mehdi  
**Superviseur / Encadrante :** Mme FARIS SOPHIA  
**Intitulé du projet :** Système de prédiction des performances académiques par Machine Learning  
**Date :** Semaine 2 (Livrable intermédiaire)  

---

## 1. INTRODUCTION ET OBJECTIFS DE LA SEMAINE 2

Conformément au cahier des charges et au planning prévisionnel sur 7 semaines, la **Semaine 2** est dédiée à la mise en place de l'environnement de développement, à l'ingestion, au nettoyage, à l'ingénierie des caractéristiques (*Feature Engineering*) et à la création de la variable cible.

### Objectifs Opérationnels Réalisés :
1. Structuration complète du dépôt Git et création d'une architecture modulaire conforme aux standards industriels du Machine Learning.
2. Téléchargement et audit de qualité des données brutes issues de l'UCI Machine Learning Repository (*Student Performance*).
3. Contrôle d'intégrité : vérification de l'absence de valeurs aberrantes, nulles ou dupliquées.
4. Discrétisation de la note finale $G_3$ en trois classes académiques équilibrées (**Faible**, **Moyen**, **Élevé**).
5. Identification et gestion méthodologique rigoureuse du risque de fuite de données (*Data Leakage*) lié aux notes intermédiaires ($G_1, G_2$).
6. Encodage binaire et polytomique (*One-Hot Encoding*) des 17 variables catégorielles.
7. Standardisation des variables numériques continues via `StandardScaler`.
8. Découpage stratifié en jeux d'entraînement ($80\%$) et de test ($20\%$).
9. Rédaction et exécution complète du notebook Jupyter de prétraitement (`notebooks/01_data_preprocessing.ipynb`).

---

## 2. AUDIT DE QUALITÉ DES JEUX DE DONNÉES BRUTS

L'expérimentation a porté sur les deux cohortes disponibles dans l'étude de Cortez et Silva (2008) :

| Métrique de qualité | Cohorte Mathématiques (`student-mat.csv`) | Cohorte Portugais (`student-por.csv`) |
| :--- | :--- | :--- |
| **Nombre d'instances ($N$)** | 395 élèves | 649 élèves |
| **Nombre initial de colonnes** | 33 attributs | 33 attributs |
| **Valeurs manquantes ($NaN$)** | 0 (0.0%) | 0 (0.0%) |
| **Lignes dupliquées strictes** | 0 (0.0%) | 0 (0.0%) |
| **Variables catégorielles (texte)** | 17 variables | 17 variables |
| **Variables numériques ($int/float$)** | 16 variables | 16 variables |

Le format initial utilise le point-virgule (`;`) comme délimiteur et un encodage standard UTF-8. Aucun nettoyage de valeurs manquantes par imputation n'a été requis sur les données sources, garantissant un jeu d'apprentissage d'excellente intégrité.

---

## 3. CRÉATION DE LA VARIABLE CIBLE ET JUSTIFICATION DES SEUILS

La variable à prédire est dérivée de la note finale continue $G_3 \in [0, 20]$. Dans le cadre d'un système d'aide à la décision pédagogique, une classification à trois niveaux a été retenue afin d'offrir une granularité d'action pertinente aux enseignants :

```mermaid
pie title Répartition des 3 Classes (Cohorte Mathématiques, N=395)
    "Moyen (10 <= G3 < 14)" : 165
    "Faible (G3 < 10)" : 130
    "Élevé (G3 >= 14)" : 100
```

### 3.1 Définition des Seuils et Signification Académique (EMSI)
* **Classe `Faible` ($G_3 < 10/20$) — Effectif : 130 élèves ($32.91\%$) :**
  - Correspond à un échec aux examens ou à une non-validation du module.
  - *Utilité décisionnelle :* Permet de déclencher un signalement automatique pour proposer un tutorat obligatoire ou un soutien personnalisé dès les premières semaines de cours.
* **Classe `Moyen` ($10 \le G_3 < 14/20$) — Effectif : 165 élèves ($41.77\%$) :**
  - Correspond à la mention *Passable* ou *Assez Bien*. L'étudiant valide son semestre mais présente des points de fragilité.
* **Classe `Élevé` ($G_3 \ge 14/20$) — Effectif : 100 élèves ($25.32\%$) :**
  - Correspond aux mentions *Bien* et *Très Bien*. L'élève fait preuve d'autonomie et d'excellence académique.

### 3.2 Équilibre des Classes
La distribution obtenue ($32.9\% \text{ Faible}$, $41.8\% \text{ Moyen}$, $25.3\% \text{ Élevé}$) évite le phénomène de déséquilibre critique (*class imbalance*). Il n'est donc pas nécessaire d'avoir recours à un sur-échantillonnage artificiel de type SMOTE à ce stade, ce qui préserve la distribution naturelle des profils.

---

## 4. GESTION STRICTE DU RISQUE DE FUITE D'INFORMATION (*DATA LEAKAGE*)

Un axe fondamental de notre travail en Semaine 2 a consisté à analyser la relation entre les notes intermédiaires ($G_1$, premier semestre ; $G_2$, second semestre) et la note finale ($G_3$).

### Matrice de Corrélation Linéaire (Pearson) :
$$\begin{pmatrix} & G_1 & G_2 & G_3 \\ G_1 & 1.000 & 0.852 & 0.801 \\ G_2 & 0.852 & 1.000 & \mathbf{0.905} \\ G_3 & 0.801 & \mathbf{0.905} & 1.000 \end{pmatrix}$$

### Constats & Décisions d'Ingénierie :
1. La variable $G_2$ présente une corrélation linéaire de **$0.905$** avec $G_3$. Un modèle entraîné avec $G_2$ apprend essentiellement une fonction affine $G_3 \approx f(G_2)$ et affiche une précision artificiellement gonflée ($> 85\%$).
2. Cependant, dans un contexte d'application réel en début d'année universitaire, **les notes $G_1$ et $G_2$ ne sont pas encore disponibles** !
3. **Solution adoptée :** Nous avons segmenté le prétraitement en deux scénarios explicites :
   - **Scénario A (Recommandé - Détection Précoce) :** Exclusion totale de $G_1$ et $G_2$. La prédiction repose exclusivement sur l'assiduité, les habitudes de travail, les échecs antérieurs et l'environnement familial.
   - **Scénario B (Suivi Évolutif) :** Inclusion de $G_1$ et $G_2$ pour servir de borne supérieure de performance.

---

## 5. PIPELINE DE TRANSFORMATION DES CARACTÉRISTIQUES

### 5.1 Encodage des Variables Qualitatives
Le jeu de données comprend 17 variables catégorielles traitées comme suit :
* **13 variables binaires :** Mappées directement sur $\{0, 1\}$ :
  - `school` : GP=0, MS=1
  - `sex` : F=0, M=1
  - `address` : R=0, U=1
  - `famsize` : LE3=0, GT3=1
  - `Pstatus` : A=0, T=1
  - Indicateurs booléens (`schoolsup`, `famsup`, `paid`, `activities`, `nursery`, `higher`, `internet`, `romantic`) : no=0, yes=1.
* **4 variables nominales polytomiques :** One-Hot Encoding avec paramètre `drop_first=True` pour éviter la colinéarité :
  - `Mjob` (5 modalités $\rightarrow$ 4 colonnes indicatrices)
  - `Fjob` (5 modalités $\rightarrow$ 4 colonnes indicatrices)
  - `reason` (4 modalités $\rightarrow$ 3 colonnes indicatrices)
  - `guardian` (3 modalités $\rightarrow$ 2 colonnes indicatrices)

À l'issue de cet encodage, le nombre de colonnes d'entrée passe de 30 (hors notes) à **39 caractéristiques numériques**.

### 5.2 Normalisation des Variables Continues
Les attributs `age` ($15 \le \text{age} \le 22$) et `absences` ($0 \le \text{absences} \le 93$) présentent des amplitudes d'échelle très disparates. Un `StandardScaler` ($\mu = 0, \sigma = 1$) est ajusté sur le sous-ensemble d'apprentissage ($Train$) et appliqué sur le sous-ensemble de test ($Test$), empêchant toute contamination informationnelle entre les plis.

---

## 6. DÉCOUPE STRATIFIÉE TRAIN / TEST ET FICHIERS PERSISTÉS

Les données ont été divisées en respectant un ratio $80\% / 20\%$ avec stratification sur `target_encoded` (seed = 42) :
* **Ensemble d'entraînement ($Train$) :** $316$ observations.
* **Ensemble de test ($Test$) :** $79$ observations.

### Inventaire des Fichiers Générés dans `data/processed/` :
1. `student_mat_cleaned.csv` : Jeu de données complet avec cibles textuelle (`target`) et encodée (`target_encoded`).
2. `student_mat_early_features.csv` : Matrice de caractéristiques du Scénario A (sans $G_1/G_2$).
3. `train_mat_early.csv` & `test_mat_early.csv` : Split stratifié prêt pour l'entraînement du Scénario A.
4. `student_mat_full_features.csv` : Matrice de caractéristiques du Scénario B (avec $G_1/G_2$).
5. `train_mat_full.csv` & `test_mat_full.csv` : Split stratifié pour le Scénario B.
6. Fichiers équivalents générés pour la cohorte Portugais (`student_por_*`).

---

## 7. CONCLUSION ET PROCHAINES ÉTAPES (SEMAINES 3 & 4)

L'ensemble des exigences de la **Semaine 2** est validé :
- [x] Dépôt Git structuré et versionné
- [x] Importation et audit des données brutes
- [x] Traitement des valeurs manquantes et doublons
- [x] Encodage binaire et One-Hot Encoding
- [x] Création et justification de la cible à 3 classes
- [x] Notebook de prétraitement exécuté de bout en bout
- [x] Documentation et gestion du Data Leakage

### Perspectives pour la Semaine 3 :
- **Analyse exploratoire approfondie (EDA) :** Visualisations univariées et bivariées détaillées (boxplots, violins, matrices de corrélation complètes).
- **Étude de l'impact des facteurs sociodémographiques :** Mesure statistique de l'influence du temps d'étude (`studytime`), des échecs passés (`failures`), de l'assiduité (`absences`) et du soutien familial sur la réussite.
