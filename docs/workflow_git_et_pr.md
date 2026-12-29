# Workflow Git, Pull Requests & Checklist des comptes externes

Ce document résume la partie **Git (SCM)** et **Azure Repos (branches, conflits, Pull Requests)** appliquée à *PredictionSystem*, ainsi que les quelques clics à faire sur les plateformes externes.

## 1. Convention de branches
- `main` : branche **protégée**, toujours stable. Aucun `git push` direct autorisé.
- `develop` : branche d'intégration pour regrouper plusieurs fonctionnalités avant passage en `main`.
- `feature/<nom>` ou `fix/<nom>` : une branche par tâche (ex : `feat/devops-complet`, `fix/seuils-notes`).

```bash
# Démarrer une nouvelle tâche proprement
git switch -c feature/ma-tache
git add .
git commit -m "feat: ajoute la fonctionnalité X"
git push -u origin feature/ma-tache
```

## 2. Pull Request (PR) et résolution de conflit
1. Ouvrir une **Pull Request** de `feature/ma-tache` vers `main` (ou `develop`).
2. La CI se lance automatiquement sur la PR grâce au déclencheur `pull_request:`.
3. Un coéquipier relit le diff et laisse des commentaires si besoin.
4. En cas de **conflit** (deux personnes modifient les mêmes lignes) :
   - Récupérer la branche cible (`git fetch origin && git merge origin/main`).
   - Ouvrir les fichiers marqués `<<<<<<<` / `=======` / `>>>>>>>`, garder la bonne version, puis committer.
5. Une fois la PR approuvée **et** la CI au vert, cliquer sur **Merge / Complete**.

## 3. Checklist des actions manuelles sur tes comptes (≈ 10 min)
Ces réglages ne peuvent pas être écrits dans le code : ils se font dans l'interface web.

### Sur GitHub (dépôt `PredictionSystem`)
- [ ] Pousser la branche `feat/devops-complet` (ou fusionner dans `main`).
- [ ] **Settings → Branches** (ou *Rulesets*) : protéger `main` :
  - Cocher *Require a pull request before merging*.
  - Cocher *Require status checks to pass before merging* → sélectionner `Build (ubuntu-latest, Python 3.11)`.
- [ ] **Settings → Environments** : créer l'environnement `recette`, cocher *Required reviewers* et t'ajouter.
- [ ] **Settings → Secrets and variables → Actions** :
  - Onglet *Variables* : `DOCKERHUB_USERNAME` = `mehdiamchiche` (ou ton identifiant exact Docker Hub).
  - Onglet *Secrets* : `DOCKERHUB_TOKEN` = ton *Personal Access Token* Docker Hub (*Read & Write*).

### Sur Docker Hub (`hub.docker.com`)
- [ ] Créer le compte / vérifier l'identifiant (`mehdiamchiche`).
- [ ] *Account settings → Personal access tokens* : générer un jeton **Read & Write** (jamais ton mot de passe).
- [ ] Pour tester un push manuel depuis ton PC :
  ```bash
  docker login -u mehdiamchiche
  docker compose build
  docker compose push app
  ```

### Sur Azure DevOps (optionnel, si le prof demande une démo Azure)
- [ ] Importer ou pousser le dépôt dans **Azure Repos**.
- [ ] **Pipelines → New pipeline → Existing Azure Pipelines YAML file** → choisir `/azure-pipelines.yml`.
- [ ] Créer l'environnement `recette` (avec approbation) et la service connection `dockerhub-connexion`.

### Sur Trello & Confluence
- [ ] Créer le tableau Trello en suivant `docs/trello_confluence/kit_trello.md`.
- [ ] Créer l'espace Confluence en suivant `docs/trello_confluence/kit_confluence.md`.
- [ ] Coller le lien du tableau Trello dans la page d'accueil Confluence (Smart Link).
