# MORPHODYNAMICA — Lot 31, v4.0

Offline passive thermal diffusion on four fixed nine-cell geometries: path, ring, 3×3 grid, and three insulated rows. Initial excess temperatures above 293 K are 0–8 K or uniformly 4 K. Each cell has heat capacity 1 J/K, each edge conductance 0.125 W/K, time step 1 s, and insulated boundaries. Synthetic parameters, not equipment measurements.

The explicit Euler update is x(t+1) = (I − L/8)x(t), with L = D − A. All 32 steps use exact integer numerators over 8^t. Total excess energy is exactly 36 J. The symmetric stochastic update preserves extrema bounds and non-increasing variance. Eigenvalues are calculated using numpy.linalg.eigvalsh and rounded to ten decimals. A separate matrix_power evaluation of the same discrete operator checks the last state within 1e-10 K; this does not independently validate the physical model or time discretization.

```sh
python -m morphodynamica examples/lot31/request.json
python -m morphodynamica.demo
python -m unittest discover -s tests -p test_morphodynamica.py -v
```

The demo uses a temporary SQLite world, eight branches, content-addressed reports and replay verification. MorphodynamicaWorld inherits ReticulumWorld. Disconnected reference cases are recorded in TERRIL. Reuse does not charge the nominal logical budget again but recalculates for verification. The 32 nominal units per experiment are not CPU measurements. Large exact integers are serialized as decimal strings. Floating-point library differences may affect byte-identical replay across environments.

Limits: edge counts differ (6, 8, 9, 12), so total conductance is not controlled across geometries. No equal-cost optimization, dynamic topology, external network, statistical percolation, critical transitions, physical coupling to RETICULUM flows, hydraulics, deployment or physical validation. This is a cumulative extension, not a rewrite of the previous thirty lots.
