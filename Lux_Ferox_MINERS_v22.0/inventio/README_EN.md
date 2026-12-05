# INVENTIO — Lot 34

Offline comparison of three fixed civil thermal experiment designs. No external data, instruments, LLM or automatic hypothesis generation.

From the package root (Python 3.10+ and inherited dependencies):

```sh
python -m inventio examples/lot34/request.json
python -m inventio.demo
python -m unittest discover -s tests -p test_inventio.py -v
```

Requests contain only `design` (`repeat`, `diverse_temperature`, `mixed`), `truth` (`A`, `B`, `C`, the synthetic generator's truth) and `seed` (unsigned 32-bit integer). Full `inventio.report.v1` reports are available through the CLI; the demo persists nine branches in a temporary directory and verifies them by replay. Residues preserve observational ambiguity and all alternatives.

Passive cooling from 313 K to 293 K. A: C=120000 J/K, G=80 W/K; B: C=108000 J/K, G=72 W/K; C: C=120000 J/K, G=88 W/K. CYBERNETICA supplies temperature and released heat, cross-checked against the analytic solution and C(T_initial-T_final). A and B have identical G/C, making temperature alone insufficient even with perfect accuracy. Heat measurements distinguish them in principle.

Three fixed designs: six temperature readings at 1800 s; three at 600 s plus three at 1800 s; three temperature readings and three heat readings at 1800 s. Synthetic analog readings are thresholded into bits with conditionally independent uniform noise of half-width 1 K or 200000 J. Thresholds are midpoints of A/C temperature or A/B heat predictions. Equal priors on the three hypotheses. All 64 binary outcomes are enumerated and weighted by their marginal probabilities. Expected information gain is prior entropy minus expected posterior entropy; expected MAP accuracy is the probability-weighted maximum posterior. Floating-point arithmetic. Analog readings are retained but not used for binary inference.

Expected gains: 0.358500 bit (repeat), 0.299207 bit (diverse temperature), 0.649516 bit (mixed). Expected MAP accuracy: 53.03%, 51.89%, 70.92%. Nine illustrative seeded outcomes are not an empirical accuracy estimate. Expected scores are exhaustive sums over model outcomes.

Limitations: equal reading counts do not imply equal real-world cost. Fixed candidate set, synthetic noise, chosen prior and thresholds, no drift or systematic bias, no calibration or physical validation. Six logical budget units per branch do not measure CPU time or joules, and omit enumeration and replay costs. INCERTITUDO persistence is inherited, but predictions call CYBERNETICA, not the earlier Monte Carlo. No global sensitivity analysis, automatic discovery, general falsification or adaptive experiment selection. Conditional posterior is not a scientific verdict.
