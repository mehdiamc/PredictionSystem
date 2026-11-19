# MAQUETTES DE L'INTERFACE UTILISATEUR (WIREFRAMES & MOCKUPS)
## PROJET DE FIN D'ANNÉE (PFA) — EMSI 2025/2026
**Livrable :** Semaine 1 — Maquettes d'Interface  
**Auteur :** Amchich El mehdi (DSIC — 5ème Année)  
**Encadrante :** Mme FARIS SOPHIA  

---

## 1. VISION ET ERGONOMIE DE L'APPLICATION

L'application web est développée sous **Streamlit**. Elle est organisée selon une navigation multi-vues (*Sidebar Navigation*) claire et responsive :
1. **🏠 Accueil & Présentation :** Contexte du PFA, objectifs, cadre éthique et avertissement légal.
2. **🔮 Simulateur de Prédiction :** Formulaire de saisie dynamique structuré en onglets, validation instantanée, estimation du niveau de performance ($Faible, Moyen, Élevé$), jauge de probabilité et facteurs explicatifs clés.
3. **📊 Exploration des Données (EDA) :** Visualisations interactives, corrélations, histogrammes et répartitions des classes.
4. **📈 Benchmark des Modèles :** Tableau comparatif des performances (Accuracy, F1-Score, Matrice de confusion).

---

## 2. MAQUETTE ÉCRAN 1 : ACCUEIL ET CADRE DU PROJET

```
+-----------------------------------------------------------------------------------+
| 🏫 ÉCOLE MAROCAINE DES SCIENCES DE L'INGÉNIEUR (EMSI)                             |
| 🎓 PFA 2025/2026 - DSIC 5ème Année | Étudiant : Amchich El mehdi                  |
+-----------------------------------------------------------------------------------+
| [Barre Latérale]      |                                                           |
|                       |  ## 📚 Système de Prédiction des Performances Académiques |
|  Navigation :         |                                                           |
|  (o) Accueil          |  Ce projet vise à concevoir un modèle d'apprentissage     |
|  ( ) Prédiction       |  automatique capable d'estimer précocement le niveau de   |
|  ( ) Exploration EDA  |  performance d'un étudiant (Faible, Moyen, Élevé) à      |
|  ( ) Benchmark ML     |  partir de son profil socio-éducatif et de son assiduité. |
|                       |                                                           |
|  Options :            |  -------------------------------------------------------  |
|  Matière : [Maths  v] |  ### ⚠️ Avertissement Déontologique et Éthique             |
|  Scénario :           |  > La prédiction générée par cet outil est STRICTEMENT     |
|  [x] Sans G1/G2       |  > indicative. Elle a pour vocation d'orienter le tutorat |
|                       |  > et ne constitue en aucun cas un jugement définitif sur  |
|                       |  > l'étudiant ou une note prédictive automatique.          |
|                       |                                                           |
|                       |  ### 📌 Métriques Clés du Dataset Retenu                  |
|                       |  +--------------------+--------------------+------------+  |
|                       |  | 395 Étudiants (Mat)| 33 Indicateurs     | 3 Classes  |  |
|                       |  +--------------------+--------------------+------------+  |
+-----------------------------------------------------------------------------------+
```

---

## 3. MAQUETTE ÉCRAN 2 : SIMULATEUR DE PRÉDICTION INDIVIDUELLE

```
+-----------------------------------------------------------------------------------+
|  🔮 ESTIMATION DE LA PERFORMANCE D'UN ÉTUDIANT                                    |
+-----------------------------------------------------------------------------------+
|  Formulaire de saisie structuré :                                                 |
|                                                                                   |
|  [ Onglet 1 : Académique ]   [ Onglet 2 : Socio-Familial ]   [ Onglet 3 : Vie ]  |
|  +-----------------------------------------------------------------------------+  |
|  | - Temps de travail hebdo : ( ) <2h   (o) 2-5h   ( ) 5-10h   ( ) >10h         |  |
|  | - Échecs scolaires antérieurs : [ 0 v ] (de 0 à 3+)                         |  |
|  | - Nombre d'absences scolaires : [---O---------] 4 absences                  |  |
|  | - Soutien scolaire supplémentaire : [ ] École   [x] Famille                |  |
|  | - Souhaite faire des études supérieures : (o) Oui   ( ) Non                  |  |
|  +-----------------------------------------------------------------------------+  |
|                                                                                   |
|  [ ⚡ CALCULER LA PRÉDICTION ]                                                    |
|  -------------------------------------------------------------------------------  |
|                                                                                   |
|  ### 🎯 Résultat de la Prédiction :                                               |
|                                                                                   |
|  +-----------------------------------------------------------------------------+  |
|  |   Niveau Estimé : [ 🟢 NIVEAU MOYEN (Admis / Mention Assez Bien) ]         |  |
|  |   Temps de réponse de l'inférence : 0.04 seconde (< 3s requis)              |  |
|  +-----------------------------------------------------------------------------+  |
|                                                                                   |
|  ### 📊 Répartition des Probabilités par Classe :                                 |
|  Faible (<10/20)    : [====                 ]  18.5%                              |
|  Moyen (10-13/20)   : [==============       ]  62.3%  <-- Prédiction Majoritaire  |
|  Élevé (>=14/20)    : [=====                ]  19.2%                              |
|                                                                                   |
|  ### 🔍 Facteurs Clés d'Influence pour ce Profil :                                |
|  - (+) Facteur protecteur : Aucun échec antérieur (`failures = 0`)                |
|  - (+) Facteur protecteur : Volonté d'études supérieures (`higher = yes`)         |
|  - (-) Facteur de risque  : Temps d'étude modéré (`studytime = 2`)                |
+-----------------------------------------------------------------------------------+
```

---

## 4. MAQUETTE ÉCRAN 3 : EXPLORATION GRAPHIQUE DES DONNÉES (EDA)

```
+-----------------------------------------------------------------------------------+
|  📊 ANALYSE EXPLORATOIRE DES DONNÉES (EDA)                                        |
+-----------------------------------------------------------------------------------+
|  Filtres : Cohorte [ Mathématiques (395) v ]   Variable cible : [ G3 (0-20) v ]   |
|                                                                                   |
|  [ Graphique 1 : Répartition des 3 Classes ]   [ Graphique 2 : Corrélation Heatmap]|
|  +-----------------------------------------+   +---------------------------------+ |
|  |   Moyen : 41.8% (n=165)                 |   | failures vs G3 : -0.36          | |
|  |   Faible : 32.9% (n=130)                |   | Medu vs G3     : +0.22          | |
|  |   Élevé  : 25.3% (n=100)                |   | studytime vs G3: +0.10          | |
|  |   [ Diagramme en barres avec couleurs ] |   | absences vs G3 : +0.03          | |
|  +-----------------------------------------+   +---------------------------------+ |
|                                                                                   |
|  [ Graphique 3 : Impact des Échecs Passés ]    [ Graphique 4 : Temps de Travail ]  |
|  +-----------------------------------------+   +---------------------------------+ |
|  |   Boxplot des notes selon 'failures'    |   |   Distribution de G3 par        | |
|  |   Chute drastique de la moyenne dès     |   |   tranche de 'studytime'        | |
|  |   le premier échec (médiane < 9)        |   |   Augmentation progressive      | |
|  +-----------------------------------------+   +---------------------------------+ |
+-----------------------------------------------------------------------------------+
```

---

## 5. MAQUETTE ÉCRAN 4 : COMPARATIF DES MODÈLES ML

```
+-----------------------------------------------------------------------------------+
|  📈 BENCHMARK ET COMPARATIF DES MODÈLES SUPERVISÉS                                |
+-----------------------------------------------------------------------------------+
|  Scénario sélectionné : [ Scénario A : Détection Précoce (Sans G1/G2) v ]         |
|                                                                                   |
|  Tableau Comparatif des Performances (Validation Croisée 5-Fold) :                |
|  +-----------------------+----------+-----------+--------+----------+-----------+ |
|  | Modèle                | Accuracy | Précision | Rappel | F1-Macro | Temps (s) | |
|  +-----------------------+----------+-----------+--------+----------+-----------+ |
|  | Régression Logistique |  0.519   |   0.505   | 0.495  |  0.498   |   0.08s   | |
|  | Random Forest (Tuned) |  0.532   |   0.521   | 0.510  |  0.512   |   0.24s   | |
|  +-----------------------+----------+-----------+--------+----------+-----------+ |
|                                                                                   |
|  Note Pédagogique sur le Scénario B (Avec G1/G2) :                                |
|  > Lorsque les notes périodiques G1 et G2 sont incluses, l'Accuracy grimpe à      |
|  > plus de 82%, illustrant l'effet de corrélation directe (Data Leakage).         |
+-----------------------------------------------------------------------------------+
```
