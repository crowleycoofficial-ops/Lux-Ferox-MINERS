# Lot 15 — MORPHOGENESIS & EVOLUTION

Offline civil geometry research prototype. Install the root and `virtual_labs/requirements.txt` dependencies. Run:

```sh
python -m morphogenesis.demo --output ./work-lot15
python -m unittest discover -s tests -p test_morphogenesis.py -v
sha256sum -c SHA256SUMS.txt
```

Five generators: trigonometric gyroid, Schwarz P and D approximations; periodic Voronoi walls; extruded 2D Gray–Scott pattern. A second spatial frequency provides a hierarchy parameter, not multiscale homogenization. Seeded mutation and parameter recombination produce traceable lineages. Search bounds: 5–24 candidates per generation, 1–10 generations, 16–48 cubed grid. Pareto objectives minimize porosity target error and the disconnected fractions of the solid and void phases (nonperiodic six-neighbor connectivity). The demonstration chooses a final candidate using an unweighted sum. All candidates and parent links are kept; `engine.regrade(report_path, target)` verifies replayed geometry hashes and evaluates retained and rejected candidates against a new porosity target without changing the original report.

The demo replays lot 14 and verifies its content-addressed snapshot; morphology is an independent synthetic experiment. The selected candidate's marching-cubes mesh fails the closed-edge incidence check: the OBJ and JSON are diagnostic research artifacts, **not fabrication-ready solids**. That defect is retained in the recovery ledger. The interface face count is a voxel proxy, not a physical surface measurement. TPMS formulas are approximations, Gray–Scott is not biological validation. No physical property validation, FEM topology optimization, coupled physics, production deployment, or automatic connection to the historical TERRIL consumer. Replays are idempotent in the same software environment. See the benchmark and complete content-addressed report in `examples/lot15/`.
