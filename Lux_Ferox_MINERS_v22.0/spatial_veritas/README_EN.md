# 42 — SPATIAL VERITAS (v5.1)

Lots 40 and 41 detect mode 4 on 24 cells. Lot 42 compares spectra on 24, 48, 96 cells and the continuum spectrum (q_k=k²). Linear mode 4 growth changes sign: +0.04365, +0.00353, -0.00706, -0.01064. Mode 4 is thus a coarse-grid-induced linear instability for this model. Modes 2 and 3 remain unstable in the continuum. Eight nonlinear simulations compare two profiles (mode 2, mode 4), two grids (24,48) and two time steps per grid. Spatial difference is measured at common nodes, not a continuum error bound. The 96-cell grid is used for spectra only. Final time-step differences close to roundoff do not establish global convergence order. Linear stability of a mode does not imply global nonlinear stability.

Offline execution from project root (NumPy, SciPy already listed dependencies):
```sh
python -m spatial_veritas examples/lot42/request.json
python -m spatial_veritas.demo
python -m unittest discover -s tests -p test_spatial_campaign.py -v
```

Reports are stored in NIDUS by digest; replay compares results, immediate reuse checks stored content without recomputation. All units are dimensionless. No network access, hardware integration or physical validation. Bitwise cross-platform numerical reproducibility is not guaranteed. NIDUS costs are accounting tokens, not joules or CPU seconds.
