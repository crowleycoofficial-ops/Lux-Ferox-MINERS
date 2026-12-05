# HEURISTICA — Lot 35, v4.4

Fixed offline passive civil cooling benchmark, using INVENTIO's three (C,G) hypotheses and two observation times (600 and 1800 s). No code generation or hardware control.

```sh
python -m heuristica examples/lot35/request.json
python -m heuristica.demo
python -m unittest discover -s tests -p test_heuristica.py -v
```

Model: y'=-(G/C)y, y=T-Tamb, y(0)=20 K. Four methods: analytical exponential, explicit Euler, classical fourth-order Runge-Kutta and truncated rational Taylor series. A 70-digit Decimal reference is cross-checked against INVENTIO predictions, whose digest is recorded. Maximum absolute error spans all six observations. Illustrative tolerances: 0.1 K, 0.001 K and 10^-6 K. Taylor's exact truncation bound excludes final floating-point conversion. The Decimal reference is not an interval-certified enclosure.

`heuristica.report.v1` stores predictions, errors, balances and separate counters for RHS evaluations, exponential calls and series terms. The energy balance is a bookkeeping identity, not independent physical validation. All 13 variants are stored in separate NIDUS branches and replayed; logical costs are not measured CPU costs.

`BENCHMARK_OFFLINE.json` also records median CPU time over 25 trials per configuration (six solves per trial), excluding persistence, Decimal comparison and provenance computation. The measurement includes fraction and result construction inside `solve`. Timings are platform-dependent. No measured electrical energy, general automatic method selection or symbolic solver. Synthetic parameters and thresholds; no physical validation or deployment.
