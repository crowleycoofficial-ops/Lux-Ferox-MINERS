# AUTONOMIA SCIENTIFICA — lot 207

`coordinate(truth, resources, available, profile, raw, qualified)` conditionne une demande distincte de ventilation civile de 180 m³/h à la résolution du diagnostic synthétique, puis appelle les lots 195 et 204. Le plan de série est bloqué si l’identifiant du concept sélectionné diffère de celui du lot 199. Les plans restent candidats, les qualifications sont hypothétiques et les stocks ne sont pas consommés. Pas de preuve causale entre le diagnostic et la conception, d’intégration NIDUS ni de pilotage physique. `verify_report` rejoue le rapport.

Benchmark: `BENCHMARK_OFFLINE.json`.

```sh
python -m examples.lot207.benchmark
python -m unittest discover -s tests -p test_autonomia207_campaign.py -v
```
