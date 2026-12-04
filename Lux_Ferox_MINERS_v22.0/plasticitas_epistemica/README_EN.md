# PLASTICITAS EPISTEMICA — lot 141

Three symmetric transition models, h=0, 1/8, 1/2. Before each observation after the first, q=h+(1−2h)p, then Bayesian update. No model knows the change dates (2, 4 or 6). Predictive Brier scores on observations and state scores on latent states known only to the benchmark. 8 × 3 × 256 evaluations. Regimes are weighted equally within stable and changing groups. HAZARD_1_8 is fixed, not inferred.

## Reproduction

```sh
python -m unittest discover -s tests -p test_plasticitas141_campaign.py -v
python -m plasticitas_epistemica.campaign
```

`BENCHMARK_OFFLINE.json` : exact rational results.

See / voir `examples/lot138/NEUROSCIENCE_METASCIENCE.md` for bibliographic motivation and limitations.
