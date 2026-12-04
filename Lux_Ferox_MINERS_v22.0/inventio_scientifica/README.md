# INVENTIO SCIENTIFICA — lot 205

Catalogue fermé des quatre hypothèses du lot 187. `gaps(hs, resources, available, used)` calcule les expériences discriminantes, déficits en euros/minutes/Wh, capacités manquantes et paires structurellement indiscernables parmi les expériences inutilisées. Sélection gloutonne minimax héritée; pas de génération ouverte d’hypothèses, recherche documentaire ni probabilités.

Benchmark: `BENCHMARK_OFFLINE.json`.

```sh
python -m examples.lot207.benchmark
python -m unittest discover -s tests -p test_autonomia207_campaign.py -v
```
