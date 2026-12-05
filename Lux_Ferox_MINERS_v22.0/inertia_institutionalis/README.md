# INERTIA INSTITUTIONALIS — lot 140

Le même posterior HAZARD_1_8 est utilisé par trois politiques de décision. Action initiale basse; changement seulement lorsque la baisse de perte de classification attendue dépasse strictement c ∈ {0, 1/4, 3/4}. Les égalités préservent l’action précédente. La perte évaluée commune est erreurs + 1/4 × changements, premier changement compris. Coûts abstraits, aucune estimation économique. Politique myope, non optimale sur horizon fini en général. 8 × 3 × 256 évaluations.

## Reproduction

```sh
python -m unittest discover -s tests -p test_plasticitas141_campaign.py -v
python -m plasticitas_epistemica.campaign
```

`BENCHMARK_OFFLINE.json` : exact rational results.

See / voir `examples/lot138/NEUROSCIENCE_METASCIENCE.md` for bibliographic motivation and limitations.
