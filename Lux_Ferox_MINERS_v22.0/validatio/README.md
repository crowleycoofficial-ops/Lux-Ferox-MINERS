# 54 — VALIDATIO

Quatre vérités synthétiques possibles testées pour chacun des trois protocoles (12 essais). Le protocole interfragment résout 4/4 classes ; les deux autres 0/4. Les quatre vérités sont conservées dans chaque protocole. Validation interne d’un modèle fini, pas validation historique ou physique indépendante. Le rapport composite persiste dans NIDUS, avec six résidus et rejeu. Les lots 55 à 57 restent à développer.

Exécution depuis la racine:

```sh
python -m validatio.campaign
python -m unittest discover -s tests -p test_historical_campaign.py -v
```

`BENCHMARK_OFFLINE.json`
