# 95 — SPECTRALIA

Exact spectral moments vᵀLv, ||Lv||² and ||L²v||², component-centered mass and Rayleigh quotient when defined. DIAGNOSTICS.json contains NumPy float64 eigendecompositions, modal weights, mass for eigenvalues > 4, reconstruction and Parseval errors. Floating diagnostics do not certify or select approximations and are excluded from replay. Eigenvectors within degenerate eigenspaces can change basis.

Synthetic thermal benchmark, equal capacities, fixed conductances, no physical validation or energy measurement.

`python -m resolutio_multiscala.campaign`

`python -m resolutio_multiscala.timing`

`python -m unittest discover -s tests -p test_resolution_campaign.py -v`
