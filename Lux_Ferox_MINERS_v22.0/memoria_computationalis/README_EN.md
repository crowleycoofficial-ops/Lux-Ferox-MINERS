# Lot 79 — MEMORIA COMPUTATIONALIS

Bounded in-process rational cache over a fixed catalog. Three modes: none (recompute), endpoint (cache by horizon), prefix (keep states 0 through n). Key: version, normalized RHS digest, method, rational step, normalized initial state. Horizons 8, 16, 32; steps 1/16, 1/32, 1/64. Euler and RK4 are kept separate. No persistent or cross-process cache. Six requests on one stream require 112, 56 or 32 updates.

From the package root:

```sh
python -m calculus_communis.campaign
python -m unittest discover -s tests -p test_common_calculus.py -v
```

`BENCHMARK_OFFLINE.json` : deterministic report / rapport déterministe.
