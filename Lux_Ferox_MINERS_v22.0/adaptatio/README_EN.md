# Lot 43 — ADAPTATIO (v5.2)

Two distinct tasks: select a spectral grid (24, 48, 96, 192 cells) against a known continuum reference, with absolute growth-rate error at most 0.005 and matching sign; then interpolate already-computed 48-cell fields (t=40, dt=0.01). Iteratively retain the sample of largest residual until the sampled maximum error is at most 0.01. The periodic closing point is not counted twice. Compare against uniform subsets of the 48 samples, with strides 12, 8, 6, 4, 3, 2, 1.

Selected spectral grids for modes 2, 3, 4: 24, 48, 96. Retained samples: 44, 44, 8 versus 48, 48, 8 uniformly. Indices and values both cost storage; no byte compression claim. No between-sample bound, adaptive PDE solver, measured CPU savings or physical validation. The selection relies on a known continuum reference. Mode 4 is a coarse-grid linear artifact.

Run the fixed offline campaign from root: `python -m morphogenesis_ii.campaign`. JSON request files describe fixed profiles rather than standalone CLI arguments.
