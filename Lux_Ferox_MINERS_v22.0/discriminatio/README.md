# 53 — DISCRIMINATIO

Trois protocoles de deux lectures binaires : répéter un pixel sur A, lire deux pixels distincts sur A, lire un pixel sur chaque fragment. Calcul exhaustif de l’entropie de la classe (motifs égaux/différents) et de sa réduction attendue. Gains 0, 0, 1 bit. Le modèle de lecture est sans bruit ; les coûts physiques ne sont pas mesurés. Pas d’optimiseur général.

Exécution depuis la racine:

```sh
python -m validatio.campaign
python -m unittest discover -s tests -p test_historical_campaign.py -v
```

`BENCHMARK_OFFLINE.json`
