# Lot 17 — NOMOS, SCALA & NEXUS (v2.6)

Additive headless NIDUS FEROX kernel extension. Two bounded local civil models; no hardware control or user-provided code execution. Legacy models use `PhysicalWorld.run`; new models use `run_physical`. Both share states, budgets, receipts, branches and TERRIL. No new skill.

## Reproduction
From the package root, with virtual laboratory dependencies installed:

```sh
python -m pip install -r requirements.txt -r virtual_labs/requirements.txt
python -m physical_framework.demo
python -m physical_framework --db work/world.db init
# Replace STATE with the identifier returned by init (or head).
python -m physical_framework --db work/world.db run examples/lot17/jobs.json --expected STATE
python -m physical_framework --db work/world.db verify
python -m unittest discover -s tests -p test_physical_framework.py -v
```

`catalog`, `head --branch main`, `fork NAME STATE` and `inspect ID` support inspection and branching. Lot 16 remains compatible with the database. Identical experiments within a branch are reused; discrepancies and execution failures are retained; invalid inputs are rejected before execution. Fixed abstract cost units, not joules. Local parallelism limited to 4 threads and 16 jobs per call; no distributed scheduler.

## AXIOM / NOMOS
Lumped civil indoor space: uniform temperature T, vapor mass m, total water M, fixed heat capacity C. G=A*k_eff/e or zero in the adiabatic case. L=2.45e6 J/kg is fixed for illustration. m_eq(T)=clamp(M/2+0.015*M*(T-25),0,M) is a synthetic constitutive assumption, not relative humidity or a measured isotherm.

## SCALA / NEXUS / CHRONOS
Ideal laminate effective conductivity (weighted harmonic mean in series, arithmetic mean in parallel) is compared with the inherited 2D solver and transferred to the lumped model. One-way scale transfer, not general homogenization. Coupled equations: dm/dt=(m_eq(T)-m)/tau, C*dT/dt=G*(Ta-T)-L*dm/dt, dQ/dt=G*(Ta-T). Simultaneous SciPy solve_ivp integration, bounded maximum step, two tolerances and 101 common sampling times. No global multi-solver clock.

## CONSERVATIO / VERITAS
Energy residual C*(T-T0)+L*(m-m0)-Q, maximum difference between integrations, domain checks, and closed linear case analytical comparison. Liquid mass is defined as M-m; zero water residual is thus a construction identity, not independent validation. Energy is also an invariant of the equations; a small residual does not validate the constitutive assumptions. Tolerance comparison is not a rigorous global error bound.

## CALIBRATIO
Bounded G fit for dry cooling T(t)=Ta+(T0-Ta)*exp(-G*t/C) with known C, T0, Ta. Early samples used for fitting, later samples for holdout only. Illustrative nonstandard thresholds 0.1 K and 0.2 K. Clean synthetic series and a series with final samples shifted +1 K test rejection. No moisture-model calibration, physical measurements or statistical interval.

## Limitations
Synthetic data; zero physical validations. No CFD, general multiphysics FEM, relative humidity, spatial moisture diffusion, detailed radiation or convection, thermal bridges, experimental calibration, physical digital twin or new external solver. No automatic STOCKPILE reinjection; local NIDUS TERRIL, incomplete legacy TERRIL connection. Inherited files unchanged except general documentation, test report and manifest. Manifest checks integrity, not authenticity.
