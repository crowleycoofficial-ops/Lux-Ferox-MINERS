# Lot 77 — TRANSITIO (v8.6)

The benchmark switches irreversibly from modal to mean-only at the first step where 3|d|/5 ≤ tolerance. In the four fixed regimes, 0 ≤ v ≤ 1, hence error cannot increase thereafter. Tolerances are 1 K and 0.1 K; 16 trials. No switch when the condition is not met within 24 steps. Switching preserves energy but discards the gap. States (20,0) and (8,8) share mean 8 K; lifting with zero gap is not inversion. Retaining the gap restores inversion but keeps two variables. No regime changes after switching, no general adaptive refinement.

| Regime (gradient) | Tolerance K | Switch step | Max error K | Mean-only transitions |
|---|---:|---:|---:|---:|
| isolated | 1 | — | 0 | 0 |
| isolated | 1/10 | — | 0 | 0 |
| coupled | 1 | 11 | 0.918643905 | 13 |
| coupled | 1/10 | 21 | 0.0888322761 | 3 |
| ambient | 1 | 19 | 0.949148692 | 5 |
| ambient | 1/10 | — | 0 | 0 |
| composite | 1 | 7 | 0.702331962 | 17 |
| composite | 1/10 | 12 | 0.0924881596 | 12 |
