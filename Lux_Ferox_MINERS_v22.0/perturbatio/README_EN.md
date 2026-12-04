# PERTURBATIO — Lot 120

For each canonical representative of 108 graphs, toggles internal edge (0,1) and separately cross-block edge (0,n/2), recanonicalizes and verifies exactly. Internal edges cancel in block sums, unlike cross-block edges. Choices are fixed and the six-vertex corpus is non-exhaustive. The two perturbed sets may overlap.

```sh
python -m perturbatio.campaign
python -m unittest discover -s tests -p test_pressio120_campaign.py -v
```

Benchmark: `BENCHMARK_OFFLINE.json`.
