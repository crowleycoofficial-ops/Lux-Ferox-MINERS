# Lot 78 — OECONOMIA COMPUTATIONALIS (v8.7)

Cinq noyaux Python flottants avec sortie identique en forme (200 paires par lot de huit trajectoires). Les erreurs sont mesurées contre la référence rationnelle et les implémentations flottantes sont contrôlées contre leurs équivalents rationnels. Les boucles effectuent une mise à jour supplémentaire non restituée après le dernier échantillon, pour toutes les méthodes. Chronométrage séparé : 11 répétitions de 300 lots par méthode, ordre tournant, échauffement initial, temps CPU du processus et temps mural. Pas d'I/O dans les boucles chronométrées. Les mesures dépendent de la machine, ne sont pas incluses dans le rejeu déterministe et ne mesurent pas la consommation énergétique.

| Méthode | CPU médian µs/lot | Mur médian µs/lot | Erreur locale max K |
|---|---:|---:|---:|
| local | 25.559 | 25.564 | 1.77635684e-15 |
| modal | 20.082 | 20.088 | 1.77635684e-15 |
| mean | 10.425 | 10.430 | 12 |
| switch_1K | 20.159 | 20.164 | 0.949148692 |
| switch_0_1K | 22.440 | 22.444 | 0.0924881596 |

Rejeu : `python -m oeconomia_computationalis.campaign`. Chronométrage : `python -c "from oeconomia_computationalis.engine import benchmark; import json; print(json.dumps(benchmark(),indent=2))"`. Les données de chronométrage livrées sont dans `TIMING.json`. Le modèle moyen est plus rapide mais perd des informations locales ; le coût du contrôle de basculement peut effacer le gain. Aucun déploiement.
