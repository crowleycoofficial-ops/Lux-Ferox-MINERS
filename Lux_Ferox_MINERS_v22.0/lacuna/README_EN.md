# LACUNA — lot 51 / v6.0

Coverage audit of the abstract spatial benchmark: three modes (2, 3, 4), five grids (24, 48, 72, 96, 144), and two observation types (linear spectrum and archived nonlinear trajectory). References come from SPATIAL VERITAS, REVALORISATIO, MORPHOSTASIS and ADAPTATIO. Included trajectories have diffusion coefficients [0.05, 1.0] and the exact mode profile. ADAPTATIO source digests are verified. MORPHOGENESIS II separately documents the absence of physical validation of polylines.

15/15 spectral cells and 6/15 nonlinear cells are documented. Nine cells lack trajectories in these sources (three modes at grids 72, 96, 144); these and one physical-validation limitation enter TERRIL. Documentary absence does not prove nonexistence; no new PDE simulation is run. Coverage criteria are curated, not automatically inferred. Coverage is not a convergence proof or validation.

`python -m lacuna.campaign` builds, persists and replays the composite report for lots 49–51 in a temporary NIDUS database. A full example is `examples/lot51/REPORT.json`. The nominal one-unit cost is not CPU time or joules; idempotent reuse still verifies the report. No service, network access or physical validation. Run `python -m unittest discover -s tests -p test_archive_map.py -v` for targeted tests.
