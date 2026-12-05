# PERTURBATIO — Lot 120

Pour chaque représentant canonique des 108 graphes, inverse une arête interne (0,1) et séparément une arête interbloc (0,n/2), puis recanonicalise et vérifie exactement. Les arêtes internes disparaissent dans la somme par bloc, contrairement aux arêtes interbloc. Les choix sont fixes et le corpus à six sommets non exhaustif. Les deux ensembles perturbés peuvent se recouvrir.

```sh
python -m perturbatio.campaign
python -m unittest discover -s tests -p test_pressio120_campaign.py -v
```

Benchmark: `BENCHMARK_OFFLINE.json`.
