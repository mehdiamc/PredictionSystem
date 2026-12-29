# Kit Confluence — Espace `EduPredict AI (EDU)`

Ce document regroupe les pages prêtes à copier dans Confluence (offre gratuite Atlassian) pour couvrir toute la partie **documentation et partage** du TP *Trello & Confluence*.

## Arborescence à créer
```text
Accueil EduPredict AI
├── Spécifications
│   └── Exigences produit (Sprint DevOps)
├── Architecture
│   └── Schéma réseau et flux CI/CD
├── Réunions
│   ├── 2026-12-29 · Sprint planning
│   └── 2026-12-29 · Post-mortem (PR bloquée par la CI)
├── Décisions
│   └── ADR-001 · Choix de PostgreSQL, GitHub Actions et Terraform
└── Guides techniques
    └── Installer et lancer le projet en local
```

---

## Page 1 — Accueil `EduPredict AI`
- **Résumé** : *EduPredict AI* est une application Python/Streamlit (PFA EMSI) qui estime le niveau académique d'un étudiant (`Faible`, `Moyen`, `Élevé`). Ce projet regroupe aussi toute la chaîne DevOps vue en TP : Git, Docker, Compose, CI/CD, Terraform.
- **Équipe** :
  | Rôle | Personne | Responsabilité |
  | --- | --- | --- |
  | Product Owner | Mehdi Amchich | Besoins, priorités du backlog |
  | Scrum Master / DevOps | Binôme / Équipe | Trello, Confluence, pipeline CI/CD |
  | Développeur | Équipe | Code Python, Dockerfile, Compose, Terraform |
  | Rédacteur | Tournant | Comptes rendus et mise à jour des guides |
- **Liens utiles** (encadré `/info`) :
  - Dépôt GitHub : `https://github.com/mehdiamc/PredictionSystem`
  - Tableau Trello : coller l'URL du tableau (affiché en Smart Link intégré)

---

## Page 2 — Exigences produit (modèle *Exigences produit*)
- **Statut** : `EN REVUE`
- **Objectif** : rendre l'application reproductible en une commande, testée automatiquement à chaque modification et présentable simplement.
- **Tableau des exigences** :
  | Besoin | Priorité | Où c'est implémenté |
  | --- | --- | --- |
  | Lancer toute la stack sans config manuelle | Must have | `compose.yaml` + `.env.example` |
  | Ne jamais exposer les mots de passe dans Git | Must have | `.gitignore` + `.env` + GitHub Secrets |
  | Bloquer un code cassé avant `main` | Must have | `.github/workflows/ci.yml` + règle de branche |
  | Isoler la base de données du réseau public | Must have | Réseaux `frontend` / `backend` + Nginx |
  | Pouvoir créer `dev`, `recette`, `prod` à l'identique | Should have | `infra/` (Terraform workspaces) |

---

## Page 3 — Compte rendu (`2026-12-29 · Sprint planning`)
- **Participants** : `@Mehdi` et équipe
- **Décisions** :
  - On garde le code ML existant de *PredictionSystem* sans casser les 9 tests déjà présents.
  - On ajoute PostgreSQL et Redis de façon **optionnelle** (repli automatique si absents).
  - On privilégie GitHub Actions pour la CI principale, tout en gardant un `azure-pipelines.yml` équivalent.
- **Tâches** :
  - [ ] `@Mehdi` Créer les secrets Docker Hub (`DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN`) sur GitHub.
  - [ ] `@Mehdi` Activer la protection de branche sur `main` (check `Build (ubuntu-latest, Python 3.11)`).
  - [ ] `@Équipe` Tester `docker compose up -d --build` sur un poste avec Docker Desktop.

---

## Page 4 — Guide technique : `Installer et lancer le projet en local`
**Encadré Info (prérequis)** : Git, Docker Desktop (ou Docker Engine + Compose v2), Python 3.11+.

```bash
# 1. Cloner le dépôt
git clone https://github.com/mehdiamc/PredictionSystem.git
cd PredictionSystem

# 2. Créer son fichier .env local à partir du modèle
cp .env.example .env
# (Ouvrir .env et choisir un vrai mot de passe PostgreSQL)

# 3. Construire et démarrer les 4 services
docker compose up -d --build

# 4. Vérifier que tout est sain (healthy)
docker compose ps
# Puis ouvrir http://localhost:8000 dans le navigateur
```

**Encadré Avertissement** : ne jamais committer le fichier `.env`, ni `infra/*.tfstate`, ni un jeton Docker Hub.

**Section dépliable « Problèmes fréquents »** :
- *Port 8000 déjà utilisé* : changer `PROXY_PORT=8088` dans `.env` puis relancer `docker compose up -d`.
- *Erreur mot de passe Postgres* : si `.env` a été modifié après le premier démarrage, lancer `docker compose down -v && docker compose up -d`.
- *App bloquée sur "Please wait..."* : vérifier que `proxy/default.conf` garde bien les lignes `Upgrade` / `Connection` pour les WebSockets Streamlit.

---

## Page 5 — Décision technique (`ADR-001`)
**Contexte** : les TP montrent Java/Maven + Azure Pipelines + Docker Compose + Terraform sur l'exemple *RoomBook*. Notre projet réel *PredictionSystem* est écrit en Python/Streamlit.

| Critère | Option retenue | Alternative écartée | Pourquoi |
| --- | --- | --- | --- |
| CI/CD principale | GitHub Actions + `azure-pipelines.yml` équivalent | Azure Pipelines seul | Le code de l'ami est déjà hébergé sur GitHub |
| Tests / couverture | `pytest` + `pytest-cov` | Réécrire en Java/Maven | Aucun intérêt de jeter un PFA complet en Python |
| Stockage historique | PostgreSQL optionnel + fallback mémoire | SQLite local | Permet de montrer volumes, `init.sql`, Adminer et réseau isolé |
| Reverse proxy | Nginx (`nginx:1.27-alpine`) | Exposer Streamlit directement | Reproduit la bonne pratique d'un seul port d'entrée |

---

## Page 6 — Post-mortem factuel (`2026-12-29 · PR bloquée sur le WebSocket / données`)
- **Contexte (exemple de traitement d'incident du TP)** : lors d'une modification sur la détection de fuite de données (`G1`/`G2`), ou d'un test volontairement cassé dans une branche `fix/test-leakage`, le test `test_no_data_leakage_in_early_features` passe au rouge dans la Pull Request.
- **Chronologie** :
  1. Ouverture de la PR depuis une branche de test.
  2. GitHub Actions lance la matrice `build`.
  3. Le test échoue : l'artefact `rapports-ubuntu-latest-py3.11` est quand même conservé grâce à `if: always()`.
  4. Le bouton *Merge pull request* reste désactivé.
- **Cause** : présence accidentelle de `G1` ou `G2` dans les variables d'entrée du Scénario A.
- **Correction & prévention** : retrait de la variable, push du correctif sur la même branche, relance verte du workflow, puis fusion.
- **Action retenue** : garder la protection de branche active sur `main` et conserver l'upload systématique des rapports de test. *(Ton factuel : on cherche des causes techniques et des garde-fous, pas des coupables.)*
