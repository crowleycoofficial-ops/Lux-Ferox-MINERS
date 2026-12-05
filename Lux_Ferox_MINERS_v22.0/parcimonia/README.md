# PARCIMONIA — lot 71 / v8.0 (FR)

Comparaison exhaustive de 256 ensembles sur le catalogue fixé. Coûts additifs arbitraires (2,2,1,1,3,1,2,3) dans l’ordre NAMES. Front de Pareto coût/nombre de signatures, et non coût/entropie. Minimum pour identifier TRUTH : 4 unités (trois ensembles). Plafond de 153 signatures : 5 unités (six ensembles), toutes lectures : 15. Le profil uniforme reste non identifiable. Aucun coût physique ou CPU mesuré.

```sh
python -m quorum_dynamica.campaign
python -m unittest discover -s tests -p test_quorum_dynamics.py -v
```

Benchmark: `BENCHMARK_OFFLINE.json`.
