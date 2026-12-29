# Kit Trello — Tableau Kanban `EduPredict AI – Sprint DevOps`

Ce fichier contient tout ce qu'il faut copier-coller dans Trello (10 minutes) pour coller au TP **Collaborer avec Trello et Confluence**.

## 1. Espace de travail et tableau
- **Espace de travail** : `EduPredict AI – Équipe EMSI` (type : Ingénierie / Informatique)
- **Tableau** : `EduPredict AI – Sprint DevOps`
- **Visibilité** : Espace de travail (ne pas mettre en Public)

## 2. Les 5 colonnes (listes), de gauche à droite
| Liste | Rôle | Qui déplace la carte ? |
| --- | --- | --- |
| **Backlog** | Idées et tâches pas encore planifiées pour ce sprint | Product Owner |
| **À faire (Sprint)** | Ce qu'on s'engage à finir pendant le sprint | L'équipe, en réunion de planification |
| **En cours** | Tâche commencée par un membre | Le développeur |
| **En revue** | Code prêt, Pull Request ouverte sur GitHub, en attente de relecture ou de test | Le développeur |
| **Terminé** | Tâche validée qui respecte la *Définition de terminé* | Le relecteur |

## 3. Étiquettes (couleurs)
- `Front` (bleu) : interface Streamlit / maquettes
- `Back` (orange) : logique Python, PostgreSQL, Redis
- `ML` (jaune) : modèle, données, anti-fuite G1/G2
- `Bug` (rouge) : anomalie ou incident
- `Doc` (vert) : README, Confluence, PDF de présentation
- `DevOps` (violet) : Git, Docker, Compose, CI/CD, Terraform

## 4. Cartes (User Stories) à créer dans le tableau
| Carte | Liste de départ | User story | Étiquettes |
| --- | --- | --- | --- |
| Protéger la branche `main` | Terminé | En tant qu'équipe, nous voulons empêcher les push directs sur `main` et exiger le passage de la CI afin d'éviter de casser l'application. | `DevOps` |
| Optimiser le Dockerfile | Terminé | En tant que développeur, je veux une image Docker multi-stage, légère et non-root afin de réduire la taille et les risques de sécurité. | `DevOps`, `Back` |
| Orchestrer la stack avec Compose | Terminé | En tant que nouvel arrivant, je veux lancer l'app, Nginx, PostgreSQL et Redis avec une seule commande (`docker compose up -d`). | `DevOps`, `Back` |
| Historiser les prédictions | En revue | En tant qu'utilisateur, je veux garder une trace des dernières prédictions si la base PostgreSQL est connectée, sans bloquer l'app sinon. | `Back`, `ML` |
| Pipeline GitHub Actions & Azure | En cours | En tant qu'équipe, nous voulons que chaque push/PR lance automatiquement le lint, les tests, la couverture et prépare l'image Docker. | `DevOps` |
| Infrastructure Terraform | À faire (Sprint) | En tant que membre DevOps, je veux décrire les réseaux, volumes et conteneurs en code avec un module et des workspaces `dev`/`recette`/`prod`. | `DevOps` |
| Rédiger le guide de présentation | À faire (Sprint) | En tant que présentateur, je veux un PDF simple qui explique chaque concept et indique où il se trouve dans le projet. | `Doc` |
| Export PDF des rapports étudiant | Backlog | En tant qu'enseignant, je veux pouvoir exporter la prédiction d'un élève en PDF depuis l'interface. | `Front` |

## 5. Exemple de carte enrichie (modèle pour les autres)
**Titre** : `Historiser les prédictions`

**Description** :
> En tant qu'utilisateur, je veux garder une trace des dernières prédictions dans PostgreSQL quand Docker Compose est actif, sans empêcher l'application de tourner en local sans base de données.
>
> Critères d'acceptation :
> - Si `DB_HOST` est absent, l'application démarre normalement sans erreur.
> - Si PostgreSQL est actif, la table `predictions` est créée automatiquement et chaque prédiction y est enregistrée.
> - Les 5 dernières prédictions s'affichent sous le formulaire.
> - Un test unitaire vérifie le mode fallback et le mode connecté (mock).

**Checklist `Définition de terminé`** :
- [ ] Code relu en Pull Request
- [ ] Tests unitaires (`pytest`) au vert
- [ ] Documentation / Confluence mise à jour

## 6. Règles d'automatisation (Butler)
1. **Clôture automatique** : *Quand* une carte est déplacée dans **Terminé**, *alors* marquer la date d'échéance comme terminée et cocher tous les éléments de la checklist `Définition de terminé`.
2. **Prise en charge** : *Quand* une carte est déplacée dans **En cours**, *alors* ajouter le membre qui l'a déplacée sur la carte.

## 7. Power-Ups recommandés
- **GitHub** : relier les cartes aux branches, commits et Pull Requests.
- **Confluence** : attacher la page de spécification ou le guide technique à la carte.
- **Calendrier** : visualiser les dates d'échéance du sprint.
