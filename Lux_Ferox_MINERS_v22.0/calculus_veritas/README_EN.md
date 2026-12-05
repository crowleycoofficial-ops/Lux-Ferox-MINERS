# 81 bis — CALCULUS VERITAS (v9.1)

The original recurrence multiplies the preceding value by an exact discrete factor; verification uses independent rational exponentiation with a separately constructed RK4 Taylor polynomial. Eight checkpoints are checked. The two endpoints are then checked in three physical coordinate systems using the direct stage evaluations from lot 81 (six exact comparisons). This tests consistency of the discrete model, not physical reality. Tests include a false value with a valid content digest: basic integrity passes but semantic verification fails.

`python -m calculus_veritas.campaign` runs the campaign. `examples/lot81bis/REPORT.json` contains the report and assets; `WORLD.sqlite3` is a persistent example database. `from calculus_veritas.campaign import ActumWorld`; `ActumWorld('examples/lot81bis/WORLD.sqlite3').verify_actum()` verifies the database. Copy the file before writing to preserve the original example.

Checks are recomputed locally; no ZK proof, signature, federation, external authority or distributed consensus is implemented. Arithmetic verification may cost more than the saved recurrence; no timing or energy measurement in this extension. The manifest excludes itself and is unsigned. No deployment.
