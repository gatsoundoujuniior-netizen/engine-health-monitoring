# Procédure MLOps : squelette du lab « Student Success »

Ce document résume la démarche MLOps suivie dans le lab, phase par phase, avec les fichiers et les commandes utilisés. Il peut servir de modèle pour reproduire la même démarche sur un autre projet.

**Cas d'étude :** prédire la réussite d'un étudiant (0 ou 1) à partir de trois variables, `note`, `absences` et `participation`. Les données sont synthétiques.

---

## Vue d'ensemble

```
 1. Cadrage ─► 2. Données ─► 3. Expérimentation ─► 4. Versionnement
                                                          │
 8. Exploitation ◄─ 7. Réentraînement ◄─ 6. Tests & ◄─ 5. Déploiement
       │                  (v2)            surveillance
       └──────────────► retour arrière (v1) si besoin
```

**Architecture déployée :**

```
Navigateur ─► Nginx (frontend, :8501) ─► /api/ ─► Gunicorn + Flask (:5001) ─► modèle scikit-learn
              └──────────── réseau Docker privé « mlops-net », orchestré par Docker Compose ────────────┘
```

**Arborescence du projet :**

```
MLOPS-LAB-STUDENT-SUCCESS/
├── colab/        notebook d'expérimentation
├── training/     generate_dataset.py, train.py (réentraînement)
├── artifacts/    modèles versionnés (model_v1, model_v2, model actif) + métriques + métadonnées
├── api/          app.py (API Flask), requirements.txt
├── frontend/     site HTML/JS
├── nginx/        default.conf (reverse proxy)
├── tests/        test_training.py, test_api.py, test_integration.py
├── scripts/      scripts bash de chaque étape
├── Dockerfile.api, Dockerfile.frontend, compose.yaml
└── docs/         journaux produits par les scripts
```

---

## Phase 1 : cadrage et préparation

**Objectif :** comprendre le besoin, définir l'architecture et vérifier le poste.

| Action | Commande ou outil |
|---|---|
| Entrer dans Ubuntu (WSL2) | `wsl` |
| Diagnostiquer le poste | `bash scripts/01_diagnostic.sh` (écrit `docs/diagnostic.txt`) |
| Vérifier le moteur Docker | `docker info --format '{{.ServerVersion}}'` |
| Vérifier que les ports sont libres | `lsof -nP -iTCP:5001 -sTCP:LISTEN` (aucune sortie = libre) |

**Point de contrôle :** Docker répond. Sous Windows, l'intégration WSL doit être activée pour Ubuntu dans Docker Desktop (*Settings → Resources → WSL integration*).

---

## Phase 2 : données

**Objectif :** disposer d'un jeu de données reproductible.

- Génération de 1 000 étudiants avec une **graine fixe** (`SEED = 42`), pour que chacun obtienne les mêmes chiffres.
- Règle de génération : un score linéaire passé dans une sigmoïde donne une probabilité, puis un tirage au sort donne l'étiquette 0 ou 1.
- Fichier : `training/generate_dataset.py`.

**Bonne pratique :** fixer les graines aléatoires et garder le code de génération versionné.

---

## Phase 3 : expérimentation (Google Colab)

**Objectif :** entraîner et évaluer un premier modèle.

| Étape | Code clé |
|---|---|
| Découpage entraînement / test | `train_test_split(test_size=0.2, stratify=y, random_state=42)` |
| Modèle v1 | `Pipeline([StandardScaler(), LogisticRegression(max_iter=1000)])` |
| Évaluation | accuracy, précision, rappel, F1, matrice de confusion |
| Export | `joblib.dump(model, ...)` + `metrics.json` + `metadata.json` |

**Résultat v1 :** accuracy 0,775, F1 0,836, matrice [[40, 25], [20, 115]].

---

## Phase 4 : versionnement

**Objectif :** chaque modèle est accompagné de ses métriques et de ses métadonnées, sous un numéro de version.

| Fichier | Rôle |
|---|---|
| `model_v1.joblib`, `metrics_v1.json`, `metadata_v1.json` | Version 1 archivée |
| `model.joblib`, `metrics.json`, `metadata.json` | Version active, servie par défaut |

**Bonne pratique :** le modèle doit être produit avec la **même version de scikit-learn** que celle de l'image Docker (vérifiable dans `metadata.json`).

---

## Phase 5 : déploiement

**Objectif :** exposer le modèle comme un service web conteneurisé.

| Composant | Fichier | Rôle |
|---|---|---|
| API | `api/app.py` | `/predict`, `/health`, `/metrics`, `/logs`, `/metadata`. Valide les entrées (erreur 400 si invalides). |
| Serveur de production | Gunicorn (dans `Dockerfile.api`) | 2 workers, journal d'accès |
| Image API | `Dockerfile.api` | `python:3.12-slim` + dépendances + code + artefacts, utilisateur non-root, healthcheck |
| Image frontend | `Dockerfile.frontend` | `nginx:1.27-alpine` + site + configuration |
| Reverse proxy | `nginx/default.conf` | `/` sert le site, `/api/` relaie vers `http://api:5000/` |
| Orchestration | `compose.yaml` | 2 services, réseau privé, ports sur 127.0.0.1, `MODEL_FILE`, `depends_on: service_healthy` |

| Action | Commande |
|---|---|
| Construire et démarrer la pile | `docker compose up -d --build` |
| Vérifier l'état | `docker compose ps` (attendu : 2 conteneurs `healthy`) |
| Tester l'API en direct | `curl -s http://127.0.0.1:5001/health` |
| Tester l'API via Nginx | `curl -s http://127.0.0.1:8501/api/health` |
| Prédire depuis le navigateur | http://127.0.0.1:8501 |

Sous PowerShell, utiliser `curl.exe` (et non `curl`) ou préfixer par `wsl`.

---

## Phase 6 : tests et surveillance

**Objectif :** prouver que tout fonctionne et observer le service en marche.

**Tests automatisés :** `bash scripts/06_tests.sh`

| Fichier | Type | Ce qui est vérifié |
|---|---|---|
| `tests/test_training.py` | Unitaire | Reproductibilité des données, absence de fuite, artefacts, métriques cohérentes |
| `tests/test_api.py` | API | Routes, erreurs 400, monitoring, chargement cohérent lors d'un retour arrière |
| `tests/test_integration.py` | Intégration | La vraie pile : API directe, Nginx, proxy, prédiction de bout en bout |

Résultat attendu : **22 passed + 6 passed**.

**Surveillance :**

| Source | Commande | Contenu |
|---|---|---|
| Journaux du conteneur | `docker compose logs --tail 20 api` | Accès Gunicorn + journaux applicatifs JSON |
| Métriques | `curl -s http://127.0.0.1:8501/api/metrics` | Nombre de requêtes et de prédictions, erreurs, latence, répartition des classes |
| Historique | `curl -s http://127.0.0.1:8501/api/logs` | Dernières prédictions (entrée, sortie, probabilité, version) |

**Limite :** les compteurs sont en mémoire, propres à chaque worker. En production : Prometheus + Grafana pour les métriques, Redis ou une base de données pour l'état partagé.

---

## Phase 7 : réentraînement et mise à jour

**Objectif :** réagir à une dérive des données en produisant une nouvelle version.

| Action | Commande |
|---|---|
| Entraîner la v2 | `bash scripts/04_train_v2.sh` (`train.py --version 2 --drift 0.6 --n 1500 --model rf`) |
| Redéployer | `bash scripts/05_redeploy.sh` (reconstruit l'image de l'API) |
| Vérifier | `curl -s http://127.0.0.1:8501/api/health` (attendu : `rf`, version 2) |
| Retour arrière | `bash scripts/09_rollback.sh 1` (`MODEL_FILE=model_v1.joblib`, sans rebuild) |
| Revenir à la version active | `bash scripts/09_rollback.sh` |

**Comparaison v1 / v2 :**

| | v1 (logreg) | v2 (Random Forest) |
|---|---|---|
| Accuracy | 0,775 | 0,787 |
| F1 | 0,836 | 0,855 |
| Matrice de confusion | [[40, 25], [20, 115]] | [[47, 38], [26, 189]] |

**Points d'attention :**
- La v2 change à la fois les données et l'algorithme : le gain ne peut pas être attribué au seul modèle.
- Aucune **porte de qualité** n'est appliquée avant le redéploiement. À ajouter en production : par exemple F1 ≥ 0,80, pas de régression par rapport à la version en service, rappel minimal sur la classe « échec ».

---

## Phase 8 : exploitation

**Objectif :** vérifier que le service survit à un arrêt complet.

| Action | Commande |
|---|---|
| Test d'arrêt et de redémarrage | `bash scripts/08_restart_test.sh` (écrit `docs/restart_test.txt`) |
| Arrêter la pile | `docker compose down` |
| Relancer sans reconstruire | `docker compose up -d` |

Les conteneurs ont `restart: unless-stopped` et repartent seuls après un redémarrage de Docker.

---

## Liste de contrôle finale (annexe C)

- [x] Docker fonctionne
- [x] Notebook exécuté (accuracy 0,775)
- [x] Version 1 en place
- [x] Pile démarrée (2 conteneurs healthy)
- [x] API directe
- [x] API via Nginx
- [x] Prédiction réelle (96,4 % en v1)
- [x] Tests (22 + 6 passed)
- [x] Version 2 (F1 0,855)
- [x] Redéploiement (version 2)
- [x] Retour arrière (version 1, logreg)
- [x] Redémarrage (healthy, prédiction OK)

---

## Principes MLOps appliqués

| Principe | Mise en œuvre dans le lab |
|---|---|
| Reproductibilité | Graine fixe, versions de bibliothèques épinglées, entraînement dans un conteneur |
| Versionnement | Modèle + métriques + métadonnées par version |
| Conteneurisation | Une image par service, construite à partir d'un Dockerfile |
| Orchestration | Docker Compose, réseau privé, healthchecks |
| Tests | Unitaires, API et intégration |
| Surveillance | Journaux structurés, `/metrics`, `/logs` |
| Mise à jour continue | Réentraînement après dérive, redéploiement |
| Résilience | Retour arrière en quelques secondes, redémarrage automatique |
