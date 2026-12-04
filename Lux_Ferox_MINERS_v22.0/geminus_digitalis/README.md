# 88 — GEMINUS DIGITALIS

Prototype thermique synthétique : graphes isolés, capacités 1 J/K, pas 1 s, conductance 0,125 W/K. Ajustement rationnel d’un polynôme du Laplacien de degré 3 sur path et ring, trois profils chacun. Constante fixée à 1 pour conserver la somme. Horizon fixe de 8 pas. Aucun actif physique ou télémétrie.

```sh
python -m deeptech_veritas.campaign
python -m unittest discover -s tests -p test_twin_campaign.py -v
```

`BENCHMARK_OFFLINE.json` · `examples/lot90/REPORT.json` · `deeptech_veritas/TIMING.json`
