# PLASTICITAS EPISTEMICA — lot 141

Comparaison de trois modèles de transition symétrique, h=0, 1/8, 1/2. Avant chaque observation après la première, q=h+(1−2h)p, puis mise à jour bayésienne. Aucun modèle ne connaît les dates de rupture (2, 4 ou 6). Scores de Brier prédictifs sur les observations, et scores d’état sur les états latents connus uniquement du banc. 8 × 3 × 256 évaluations. Les régimes sont pondérés uniformément à l’intérieur des groupes stable et changeant. HAZARD_1_8 est fixé, non estimé.

## Reproduction

```sh
python -m unittest discover -s tests -p test_plasticitas141_campaign.py -v
python -m plasticitas_epistemica.campaign
```

`BENCHMARK_OFFLINE.json` : exact rational results.

See / voir `examples/lot138/NEUROSCIENCE_METASCIENCE.md` for bibliographic motivation and limitations.
