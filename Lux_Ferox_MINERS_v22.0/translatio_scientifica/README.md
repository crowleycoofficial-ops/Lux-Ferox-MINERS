# 107 — TRANSLATIO SCIENTIFICA

Résolution exacte par le lot 105, une fois par cas canonique, puis remise à l’échelle et permutation. Les 126 sorties sont comparées à des trajectoires indépendantes calculées par flux dans les coordonnées physiques. 133 applications du Laplacien contre 1008 balayages de liens physiques : compteurs de travail, pas équivalence de coût. TIMING.json compare la méthode partagée au calcul séparé qui conserve les neuf états; construction et contrôles d’équivalence inclus, persistance et validation externe exclues.

## Reproduction

```sh
python -m invariantia_universalis.campaign
python -m unittest discover -s tests -p test_universitas108_campaign.py -v
```

`BENCHMARK_OFFLINE.json`
