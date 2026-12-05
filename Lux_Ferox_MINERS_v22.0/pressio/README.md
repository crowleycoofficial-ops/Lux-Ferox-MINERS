# PRESSIO — Lot 118

Rejoue les 336 panels maximaux du lot 117, à 4/8/12/16 unités, selon deux tarifs : unité par essai ou 1+ceil(nombre d’arêtes/3). Le préfixe s’arrête au premier essai non finançable, sans sauter de cas. Les tarifs sont hypothétiques, sans mesure CPU/énergie.

```sh
python -m perturbatio.campaign
python -m unittest discover -s tests -p test_pressio120_campaign.py -v
```

Benchmark: `BENCHMARK_OFFLINE.json`.
