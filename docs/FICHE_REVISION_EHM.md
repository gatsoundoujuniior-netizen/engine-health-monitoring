# Fiche de révision du projet de surveillance des moteurs d’avion

## 1. Objectif du projet

Apprendre le comportement habituel d’un moteur à partir de relevés de vol. Un écart persistant peut attirer l’attention d’un ingénieur maintenance. Plusieurs causes peuvent expliquer cet écart, dont une dégradation, une mesure erronée ou des conditions de vol inhabituelles.

## 2. Température des gaz d’échappement (EGT)

L’EGT mesure la température des gaz en sortie de turbine. Quand on demande davantage de poussée, le moteur consomme généralement plus de carburant et l’EGT monte souvent. Le N1 mesure la vitesse de rotation de l’ensemble basse pression du moteur, généralement en pourcentage d’une vitesse de référence. Il donne une indication sur le régime moteur.

L’altitude, le Mach et la température extérieure modifient les conditions dans lesquelles l’air arrive au moteur. Deux relevés au même N1 peuvent donc présenter des EGT différentes. Pour suivre l’évolution du moteur, on compare des relevés en croisière stabilisée et on tient compte des conditions de vol.

La marge d’EGT est l’écart entre une limite de température et l’EGT de référence obtenue dans des conditions définies. L’erreur de reconstruction compare, elle, une mesure réelle à la reconstruction du modèle.

### Les mesures d’un relevé de vol

| Mesure | Définition | Unité courante |
| --- | --- | --- |
| Altitude | Hauteur de l’avion par rapport à une référence, par exemple le niveau moyen de la mer. | Pieds (ft) ou mètres (m) |
| Mach | Rapport entre la vitesse de l’avion par rapport à l’air et la vitesse du son dans cet air. Mach 0,8 correspond à 80 % de la vitesse locale du son. | Sans unité |
| Régime moteur (N1) | Vitesse de rotation de l’ensemble basse pression, qui entraîne la soufflante sur un turboréacteur à double flux. | Pourcentage d’une vitesse de référence |
| Débit de carburant | Masse de carburant fournie à un moteur par unité de temps. | kg/h ou lb/h |
| EGT | Température des gaz d’échappement mesurée dans la partie chaude du moteur, à un emplacement défini par sa conception. | °C |

## 3. Autoencodeur (AE) et erreur de reconstruction

Un relevé contient par exemple l’altitude, le Mach, le N1, le débit de carburant et l’EGT. L’encodeur transforme ces cinq mesures en un petit résumé, par exemple deux nombres. On appelle ce résumé la représentation latente. Le décodeur s’en sert pour reconstruire les cinq mesures. Pendant l’entraînement, les valeurs d’entrée servent aussi de valeurs cibles. Avec un résumé de petite taille, le modèle apprend à exploiter les relations récurrentes entre les mesures.

Exemple fictif pour l’EGT seule.

| EGT mesurée | EGT reconstruite | Écart absolu |
| --- | --- | --- |
| 650 °C | 648 °C | 2 °C |
| 680 °C | 652 °C | 28 °C |

Dans le TP, le score additionne les écarts au carré sur les variables standardisées. La standardisation permet de combiner des mesures exprimées dans différentes unités. Les contributions individuelles aident à savoir quels paramètres examiner. Un seuil défini sur les données de validation sert à interpréter le score et son évolution sur plusieurs vols aide à repérer les écarts persistants.

### Interpréter le score sur plusieurs vols

Deux relevés peuvent avoir le même score total avec des contributions différentes. Avec des écarts standardisés de 0,1 pour le N1, 0,2 pour le débit de carburant et 1,5 pour l’EGT, le score vaut 2,30 et l’EGT contribue pour 2,25. Si on échange les écarts du débit et de l’EGT, le score reste à 2,30 et le débit devient le principal contributeur.

Avec un seuil fictif de 2,0, la série 2,30 → 0,40 → 0,50 présente un pic isolé. La série 2,10 → 2,40 → 2,80 présente un écart qui persiste et augmente sur des vols comparables. Si l’EGT contribue le plus, on vérifie les conditions de vol, le régime moteur, le débit de carburant et la qualité de la mesure d’EGT avant d’attribuer une cause.

### Choisir le seuil d’alerte

L’autoencodeur calcule le score. Le seuil indique à partir de quel score on déclenche une alerte. Un score de 2,30 dépasse un seuil de 2,0 et reste sous un seuil de 2,5.

On teste plusieurs seuils sur les mêmes scores de validation. Si 100 relevés normaux donnent 10 alertes avec le premier seuil et 2 avec un seuil plus élevé, les taux de fausses alertes sont respectivement de 10 % et 2 %. Un seuil plus élevé peut aussi laisser passer des anomalies. On peut mesurer cet effet en ajoutant des hausses artificielles d’EGT à des relevés et en comptant les cas détectés.

Le seuil s’applique aux nouveaux relevés tant qu’il reste adapté. La persistance d’un écart se juge sur la succession des scores de plusieurs vols comparables.

## 4. Autoencodeur variationnel (VAE)

L’AE représente chaque relevé par un point. Le VAE produit une distribution de points possibles, décrite par un centre et une dispersion. Il peut tirer plusieurs points et reconstruire le relevé à partir de chacun. Son entraînement cherche à bien reconstruire les données tout en régularisant les distributions apprises.

Dans le projet, l’AE permet de tester la détection par reconstruction. Le VAE permet de vérifier si une représentation probabiliste améliore la détection. On compare aussi les deux à une référence linéaire, l’ACP. Un critère de comparaison est le nombre d’anomalies détectées à taux de fausses alertes comparable.

## 5. Contrôle qualité de C-MAPSS FD001

FD001 contient 20 631 cycles de 100 moteurs simulés. Le fichier d’entraînement contient 21 capteurs, dont six constants sur ce fichier (1, 5, 10, 16, 18 et 19). Le contrôle a relevé zéro valeur manquante ou infinie, zéro doublon moteur-cycle et aucune rupture dans la numérotation des cycles.

Pour l’autoencodeur, on retient les capteurs variables et on ajuste la standardisation sur les données d’entraînement. Le nombre de cycles restants sert à évaluer le score d’anomalie.

## 6. Corrélation de Spearman

La corrélation de Spearman compare l’ordre des valeurs de deux variables. Elle va de −1 (ordres inversés) à +1 (même ordre). Une valeur proche de zéro indique une faible association de rang.

On la calcule pour chaque moteur entre le nombre de cycles restants et le score d’anomalie. Une valeur négative indique que le score tend à augmenter à l’approche de la panne. La médiane résume les résultats des moteurs évalués.

## Questions de révision

1. Pourquoi une EGT plus élevée au décollage qu’en croisière peut-elle être normale ?
2. Quels nombres entrent dans l’autoencodeur et que cherche-t-il à reconstruire ?
3. Si l’EGT mesurée est de 670 °C et l’EGT reconstruite de 655 °C, quel est l’écart absolu ?
4. Que produit l’encodeur d’un AE ? Que produit celui d’un VAE ?

Pour la question 3, l’écart est de **15 °C**. Le score complet utilise les erreurs sur l’ensemble des variables standardisées.

Source du projet — [TP Engine Health Monitoring MLOps](TP%20Engine%20Health%20Monitoring%20MLOps.pdf), sections 1 à 3.
