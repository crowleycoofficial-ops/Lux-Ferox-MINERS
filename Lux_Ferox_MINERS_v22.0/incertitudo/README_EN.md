# INCERTITUDO — Lot 33 / v4.2

Offline uncertainty propagation for a fixed passive lumped civil thermal specimen. The observable is excess temperature after 1800 s, starting at 313 K in a constant 293 K environment. Synthetic ranges: heat capacity 108–132 kJ/K, conductance 72–88 W/K. Nominal values 120 kJ/K and 80 W/K. No physical measurements or calibration.

## Methods

- INTERVALLUM: exact rational bounds for G/C and C/G. The monotone solution 20 exp(-1800 G/C) gives rectangular support extrema, evaluated in floating point without outward rounding. This common envelope may be loose for a particular dependence model.
- PROBABILITAS / CORRELATIO: synthetic uniform marginals, independent pairs of parameters, identical ranks (proportional parameters in this particular case), opposite ranks. Sample pairs are independent draws under the assumed law; 256, 1024 and 4096 samples use nested prefixes of a seeded sequence. Interpolated sample quantiles are descriptive, not confidence intervals or measured physical probabilities. Standard error estimates sampling uncertainty of the mean only.
- PROPAGATIO: actual historical `cybernetica.engine.transition` call, with zero heat input, compared with the analytical expression and energy balance. Both use the same physical model; no independent physical validation.
- SENSIBILITAS: local derivatives and elasticities, not global sensitivity indices.
- SCALA VERITAS: explicit Euler at nominal inputs with 8, 32, 128, 512 and 2048 steps; numerical error is distinct from input dispersion. No automatic stopping or conclusion filtering. No measured CPU or electrical savings.
- TERRIL: retains uncalibrated assumptions and numerical refinement notes. All generated observations are retained in the report.

## Run

From the package root, with inherited dependencies available:

```sh
python -m incertitudo examples/lot33/request.json
python -m incertitudo.demo
python -m unittest discover -s tests -p test_incertitudo.py -v
```

`incertitudo.report.v1` records inputs, observations, bounds, metrics, refinement and residues. `IncertitudoWorld` extends `MultiscalaWorld` with content-addressed persistence and replay verification. The demo uses a temporary database and nine branches. Logical cost = sample count + 2728 Euler steps; verification work and physical compute costs are excluded. Existing report retrieval verifies by recalculation. No hardware, deployment, network, arbitrary model execution, general uncertain multiscale solver or measured calibration.
