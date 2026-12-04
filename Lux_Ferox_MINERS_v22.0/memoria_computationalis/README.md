# Lot 79 — MEMORIA COMPUTATIONALIS

Cache rationnel en mémoire, borné au catalogue fixe. Trois modes : none (recalcul), endpoint (cache par horizon), prefix (conservation des états de 0 à n). Clé : version, empreinte du RHS normalisé, méthode, pas rationnel, état initial normalisé. Les horizons sont 8, 16, 32 et les pas 1/16, 1/32, 1/64. Les méthodes Euler et RK4 sont séparées. Aucun cache persistant ou partagé entre processus. Exemple : six demandes sur un flux exigent 112, 56 ou 32 mises à jour.

Depuis la racine du paquet :

```sh
python -m calculus_communis.campaign
python -m unittest discover -s tests -p test_common_calculus.py -v
```

`BENCHMARK_OFFLINE.json` : deterministic report / rapport déterministe.
