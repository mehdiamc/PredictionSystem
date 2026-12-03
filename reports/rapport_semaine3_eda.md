# RAPPORT TECHNIQUE D'ÉTAPE — SEMAINE 3
## ANALYSE EXPLORATOIRE DES DONNÉES (EDA)
**Filière :** Ingénierie DSIC — 5ème Année (2025/2026)  
**Établissement :** École Marocaine des Sciences de l'Ingénieur (EMSI)  
**Étudiant :** Amchich El mehdi  
**Superviseur / Encadrante :** Mme FARIS SOPHIA  
**Intitulé du projet :** Système de prédiction des performances académiques par Machine Learning  
**Date :** Semaine 3 (Livrable intermédiaire)  

---

## 1. OBJECTIFS DE LA SEMAINE 3

Conformément au planning du cahier des charges, la **Semaine 3** est dédiée à l'Analyse Exploratoire des Données (*Exploratory Data Analysis — EDA*) afin de comprendre les distributions, corrélations, facteurs déterminants de la réussite et l'équilibre des classes avant la phase de modélisation.

### Livrables produits :
1. **Notebook d'EDA complet et exécuté avec graphiques embarqués :** [`notebooks/02_exploratory_data_analysis.ipynb`](../notebooks/02_exploratory_data_analysis.ipynb)
2. **Module Python réutilisable pour l'EDA et l'application :** [`src/eda.py`](../src/eda.py)
3. **5 planches graphiques haute résolution :** enregistrées dans `reports/figures/`

---

## 2. STATISTIQUES DESCRIPTIVES CLÉS (MATHÉMATIQUES, $N=395$)

| Variable | Moyenne | Écart-type | Min | Médiane (50%) | Max | Asymétrie (*Skew*) | Observation |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `G3` (Note finale) | **10.42** | 4.58 | 0 | 11.0 | 20 | -0.73 | Moyenne proche du seuil 10/20 ; pic de 38 zéros (`G3=0`). |
| `G1` (Période 1) | 10.91 | 3.32 | 3 | 11.0 | 19 | +0.24 | Variable continue quasi-symétrique. |
| `G2` (Période 2) | 10.71 | 3.76 | 0 | 11.0 | 19 | -0.43 | Très fortement corrélée à `G3`. |
| `age` | 16.70 | 1.28 | 15 | 17.0 | 22 | +0.47 | Majoritairement 15–18 ans. |
| `absences` | 5.71 | 8.00 | 0 | 4.0 | 75 | **+3.67** | Forte asymétrie à droite (valeurs extrêmes jusqu'à 75). |
| `failures` | 0.33 | 0.74 | 0 | 0.0 | 3 | **+2.39** | Majorité à 0 échec, mais fort pouvoir discriminant. |
| `studytime` | 2.04 | 0.84 | 1 | 2.0 | 4 | +0.63 | Principalement 2 à 5 h/semaine. |
| `Medu` / `Fedu` | 2.75 / 2.52 | 1.09 / 1.09 | 0 | 3.0 / 2.0 | 4 | -0.32 / -0.03 | Éducation parentale modérée à élevée. |

### Découverte importante sur les absences et `G3 = 0` :
* **38 étudiants ($9.6\%$)** obtiennent exactement **`G3 = 0`**, et **100% d'entre eux ont `absences = 0`** (profil caractéristique d'un abandon en cours d'année ou d'une absence de note finale non comptabilisée dans les absences).
* Sur l'ensemble brut, cela masque la corrélation des absences ($r = +0.034$). Dès que l'on restreint l'analyse aux **357 étudiants effectivement évalués (`G3 > 0`)**, les absences présentent une corrélation négative nette avec la note finale (**$r = -0.213$**).

---

## 3. CORRÉLATIONS ET VARIABLES LES PLUS INFLUENTES

### 3.1 Confirmation du risque de fuite de données (*Data Leakage*)
* $G_2 \leftrightarrow G_3$ : **$r = +0.905$**
* $G_1 \leftrightarrow G_3$ : **$r = +0.801$**

Ces deux variables rendraient la prédiction triviale en fin d'année, mais sont indisponibles pour une détection précoce en début d'année. Le maintien de notre **Scénario A (sans $G_1/G_2$)** est donc pleinement validé.

### 3.2 Facteurs précoces les plus discriminants (hors $G_1, G_2$)
1. **Échecs antérieurs (`failures`, $r = -0.360$) :**
   - `0` échec : **25.0%** Faible | **43.9%** Moyen | **31.1%** Élevé.
   - `1` échec : **52.0%** Faible | **44.0%** Moyen | **4.0%** Élevé.
   - `2` échecs : **82.4%** Faible | **11.8%** Moyen | **5.9%** Élevé.
2. **Projet d'études supérieures (`higher`) :**
   - `higher = no` ($n=20$) : **65.0%** Faible | **35.0%** Moyen | **0.0%** Élevé.
   - `higher = yes` ($n=375$) : **31.2%** Faible | **42.1%** Moyen | **26.7%** Élevé.
3. **Niveau d'éducation de la mère (`Medu`, $r = +0.217$) :** Les élèves dont la mère a suivi des études supérieures (`Medu = 4`) obtiennent la médiane la plus élevée.
4. **Âge (`age`, $r = -0.162$) & Sorties (`goout`, $r = -0.133$) :** Les étudiants plus âgés (souvent en retard scolaire) et ceux qui sortent très fréquemment (`goout = 4, 5`) affichent davantage de résultats faibles.
5. **Temps d'étude (`studytime`, $r = +0.098$) :** À partir de 5 h/semaine (`studytime >= 3`), la part d'étudiants en classe *Élevé* augmente nettement.
6. **Causalité inverse sur `schoolsup` :** Les élèves inscrits au soutien scolaire ont plus souvent une note *Faible* car ce soutien est justement ciblé sur les élèves déjà en difficulté.

---

## 4. DIAGNOSTIC DE L'ÉQUILIBRE DES CLASSES

| Classe Cible | Mathématiques ($N=395$) | Portugais ($N=649$) |
| :--- | :---: | :---: |
| **Faible ($G_3 < 10$)** | 130 (**32.91%**) | 100 (**15.41%**) |
| **Moyen ($10 \le G_3 \le 13$)** | 165 (**41.77%**) | 355 (**54.70%**) |
| **Élevé ($G_3 \ge 14$)** | 100 (**25.32%**) | 194 (**29.89%**) |
| **Ratio de déséquilibre (Max / Min)** | **1.65x** *(Équilibré)* | **3.55x** *(Déséquilibre modéré)* |

### Implications pour la Modélisation (Semaine 4) :
* **Cohorte Mathématiques (jeu principal) :** Avec un ratio de **1.65x**, le jeu de données est suffisamment équilibré pour entraîner nos modèles avec un découpage stratifié sans nécessiter de sur-échantillonnage synthétique obligatoire, tout en conservant le **F1-score macro** comme métrique de référence et en testant `class_weight='balanced'` en hyperparamètre.
* **Cohorte Portugais (jeu secondaire) :** Le ratio de **3.55x** (classe *Faible* minoritaire à 15.4%) justifiera l'activation de la pondération des classes (`class_weight='balanced'`) lors des tests comparatifs.
* **Choix des algorithmes :** Les relations non linéaires (anomalie `G3=0`, effets de seuil sur `failures` et `absences`) confirment la pertinence de confronter un modèle linéaire régularisé (**Régression Logistique**) à des modèles basés sur des arbres (**Random Forest**, et éventuellement **Gradient Boosting**).
