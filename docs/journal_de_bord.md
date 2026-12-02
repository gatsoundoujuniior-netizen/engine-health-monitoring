# Journal de bord

Une ligne par décision technique, la plus récente en haut (section 10 du TP).

| Date | Phase | Décision | Raison | Preuve |
|---|---|---|---|---|
| 2 déc. 2026 | 3 (banc) | Sur C-MAPSS FD001, l'AE (latent 3, caché 32) bat l'ACP (3 composantes) | Spearman médian (cycles restants vs score) : AE −0,406, ACP −0,306 ; 15/15 moteurs d'évaluation négatifs pour les deux | `notebooks/02_exploration_cmapss.ipynb`, dernière cellule |
| 2 déc. 2026 | 1 | Recherche des paramètres DASHlink par lookarounds au lieu de `\b` | `\bN1\b` ne trouve pas `N1_1` car `_` est un caractère de mot : le N1 de chaque moteur était raté | `tests/test_dashlink_adapter.py` |
| 2 déc. 2026 | 1 | Dépôt GitHub créé, rendu public ; données hors Git (`.gitignore`) | Le dépôt sert de portfolio ; les données seront versionnées par DVC (Phase 2) | — |
| nov. 2026 | 3 (banc) | Entraînement sur les 20 premiers cycles de chaque moteur d'entraînement (70/15/15 moteurs, graine 42) | Approximation d'un fonctionnement sain ; valeur à vérifier | Notebook, cellule « Préparer les entrées » |
| nov. 2026 | 1 (banc) | Exclusion des capteurs 1, 5, 10, 16, 18, 19 sur FD001 | Constants sur tout le fichier d'entraînement : aucune information | Notebook, contrôle qualité |
| 7 nov. 2026 | Cadrage | Exploration sur Colab, code de production dans le dépôt Git | Pas de téléchargement local. Le notebook n'est pas un livrable. | TP, section 2.1 |
| 7 nov. 2026 | Cadrage | Données réelles DASHlink en principal, C-MAPSS comme banc de validation | Pas de données moteur réelles avec pannes publiques. La simulation sert à prouver la méthode. | TP, section 2 |
| 7 nov. 2026 | Cadrage | Modèles AE et VAE, avec l'ACP comme baseline | Détection sans étiquettes. Le VAE répond au besoin de ML probabiliste. | TP, section 1.2 |
