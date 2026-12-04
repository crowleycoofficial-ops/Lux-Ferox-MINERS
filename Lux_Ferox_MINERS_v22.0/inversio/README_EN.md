# INVERSIO — lot 61 (v7.0)

Finite inverse problem: four occupied positions on a twelve-position circle. Enumerate 495 subsets and quotient by rotations and reflections using the canonical function from COGNITIO GEOMETRICA (lot 60). Retain 29 classes and their multiplicities. This is neither real-world localization nor validated archaeological reconstruction.

`invert(observed)` accepts seven autocorrelation counts (lags 0–6), integers from 0 to 4 or `None` for unknown values. Lags 7–11 are redundant by symmetry. Return every compatible class, including an empty list for inconsistent observations. Never impute unknown values. `catalog()` returns classes and multiplicities. `run()` reports reconstruction stages, the homometric pair and an inconsistent control.

Result: 29 → 29 → 12 → 6 → 3 → 3 → 2 → 2 classes as the seven counts are added in order. Each final class has 24 labelled configurations. Exact autocorrelation alone does not distinguish them.

Scope: fixed catalogue, exact integer counts, no noise at this stage, no extrapolation to real images. The lot 60 reference is recomputed and its canonical digest recorded. Run the campaign: `python -m complementaritas.campaign`.
