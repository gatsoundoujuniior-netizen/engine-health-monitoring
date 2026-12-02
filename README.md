# Engine Health Monitoring (EHM) — MLOps

Système de surveillance de santé moteur d'avion : un autoencodeur apprend le comportement normal d'un moteur à partir de relevés de vol, et son erreur de reconstruction sert de score de santé, sans étiquette de panne. Le projet est industrialisé de bout en bout (DVC, MLflow, FastAPI, Docker, Prometheus/Grafana, Evidently, CI/CD).

Sujet complet : [docs/TP Engine Health Monitoring MLOps.pdf](docs/TP%20Engine%20Health%20Monitoring%20MLOps.pdf)

## Données

| Niveau | Dataset | Rôle |
|---|---|---|
| 1. Principal | NASA DASHlink, tail 652 (réel, sans étiquettes) | Apprentissage du comportement normal |
| 2. Généralisation | DASHlink, autres avions de la flotte | Test hors distribution |
| 3. Banc de validation | NASA C-MAPSS (simulé, dégradation connue) | Prouver que le score monte avant la panne |

Les données ne sont pas dans Git. Pour C-MAPSS, placer `CMAPSSData.zip` à la racine du dépôt.

## Avancement

| Phase | Contenu | État |
|---|---|---|
| 1 | Accès aux données, catalogue des paramètres, qualité | En cours : adaptateur DASHlink écrit et testé ; contrôle qualité C-MAPSS fait |
| 2 | Croisière stabilisée, snapshots, DVC | À faire |
| 3 | ACP, AE, VAE, validation sans étiquettes | Commencé sur C-MAPSS (ACP et AE) |
| 4 | MLflow, registre, model card | À faire |
| 5 | API FastAPI + Docker | À faire |
| 6 | Prometheus, Grafana, Evidently | À faire |
| 7 | CI/CD et généralisation | À faire |

## Premiers résultats (banc C-MAPSS FD001)

Entraînement sur les 20 premiers cycles de 70 moteurs, évaluation sur 15 moteurs jamais vus. Corrélation de Spearman entre le score et le nombre de cycles restants (négatif = le score monte à l'approche de la panne) :

| Modèle | Spearman médian | Moteurs avec corrélation négative |
|---|---|---|
| ACP (3 composantes) | −0,306 | 15/15 |
| Autoencodeur (latent 3) | −0,406 | 15/15 |

Source : [notebooks/02_exploration_cmapss.ipynb](notebooks/02_exploration_cmapss.ipynb).

## Structure

```
src/ehm/adapters/   un adaptateur par dataset vers le schéma commun
notebooks/          exploration uniquement
configs/            un YAML par dataset
tests/              tests sur données synthétiques
docs/               journal de bord, fiche de révision, sujet
```

## Lancer les tests

```bash
pip install -r requirements.txt
python -m pytest -q
```

## Journal de bord

Chaque décision technique et sa justification : [docs/journal_de_bord.md](docs/journal_de_bord.md).
