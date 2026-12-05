# DIVERGENTIA COGNITIVA — lot 113

Cinq heuristiques statiques sur les mêmes deux corpus. RANDOM mélange ; CLASSICUS privilégie régularité puis connexité ; MAD SCIENTIST privilégie écart de densité à la moitié puis étendue des degrés ; FALSIFICATOR privilégie la variance des degrés ; TRANSVERSALIS parcourt les strates (nombre d’arêtes, connexité, régularité) à tour de rôle. Les caractéristiques sont calculées sans consulter les résultats. Budget de huit sélections distinctes par panel, 24 graines d’ordre par corpus. Les graines ne sont pas des expériences indépendantes. Les coûts de construction du corpus et de tri ne sont pas mesurés.

```sh
python -m ignis_scientificus.campaign
python -m unittest discover -s tests -p test_ignis114_campaign.py -v
```
