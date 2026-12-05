# Lot 80 — ISOMORPHIA

Calls formalis.engine.analyze to verify canonical RHS -y and declared assumptions. Three domains: excess temperature (20 K, 1500 s), RC voltage (12 V, 10 s), abstract state (1, 60 s). Substitution y=x/S, tau=t/ts preserves solutions under the fixed assumptions. Four negative controls: quadratic, forced_thermal, invalid_units, unknown_denominator. No general isomorphism proof, physical identity or nonpublic data access.

From the package root:

```sh
python -m calculus_communis.campaign
python -m unittest discover -s tests -p test_common_calculus.py -v
```

`BENCHMARK_OFFLINE.json` : deterministic report / rapport déterministe.
