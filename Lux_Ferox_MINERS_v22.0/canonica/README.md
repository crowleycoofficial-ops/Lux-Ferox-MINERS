# 106 — CANONICA

Représentation normalisée de 42 fixtures de SCIENTIA COMPOSITA dans trois domaines passifs. Les permutations sont déclarées, pas découvertes. Les constantes sont synthétiques. La clé inclut le graphe non pondéré réindexé, le pas sans dimension, le nombre de pas et l’état initial normalisé. Les quatre contrôles négatifs testent les modifications de pas, topologie, état initial et source.

## Reproduction

```sh
python -m invariantia_universalis.campaign
python -m unittest discover -s tests -p test_universitas108_campaign.py -v
```

`BENCHMARK_OFFLINE.json`
