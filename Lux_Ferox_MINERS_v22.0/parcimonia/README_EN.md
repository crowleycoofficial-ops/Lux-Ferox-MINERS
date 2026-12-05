# PARCIMONIA — lot 71 / v8.0 (EN)

Exhaustive comparison of 256 subsets of the fixed catalog. Arbitrary additive costs (2,2,1,1,3,1,2,3) in NAMES order. Pareto frontier uses cost/signature count, not cost/entropy. Minimum cost for TRUTH: 4 units (three subsets). Ceiling of 153 signatures: 5 units (six subsets); all readings cost 15. Uniform profile remains unidentifiable. No physical or CPU cost measured.

```sh
python -m quorum_dynamica.campaign
python -m unittest discover -s tests -p test_quorum_dynamics.py -v
```

Benchmark: `BENCHMARK_OFFLINE.json`.
