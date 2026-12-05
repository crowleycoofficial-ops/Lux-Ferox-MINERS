# Lot 14 — VIRTUAL LABORATORIES (v2.3)

Offline prototype. The stock, forge dossiers and workshop report are replayed before calculations. Lots 01–13 engines are unchanged. Outputs are SHA-256 content-addressed, with SQLite receipts and a local residue queue; no scientific maturity is promoted. Independent synthetic benchmarks are kept separate from panel experiments.

## Installation and reproduction

From the package root in a compatible Python 3.10+ environment:

```sh
python -m pip install -r requirements.txt -r virtual_labs/requirements.txt
python -m virtual_labs.demo --output lab-run
python -m unittest discover -s tests -p test_virtual_labs.py -v
```

Install prior lots' dependencies according to their guides for the full regression suite. Previous network tests remain simulated. The demo builds its own synthetic input. `python -m virtual_labs --help` lists inputs for existing dossiers: stock, snapshot identifier, request, forge report, outbox, workshop report, output and ledger. Use persistent storage; no remote API, keys or cloud costs are required.

## Models and criteria

- THERMAL/MATERIAL: 2D stationary scalar isotropic finite-volume conduction, perfect contact, fixed-temperature faces, insulated sides and unit out-of-plane depth. Half-cell resistances, interface-aligned meshes, two resolutions (8 then 16 cells per phase on the partition axis) and both conductivity bounds per panel. Comparison against 1D and flux balance with 1e-8 absolute/relative tolerance in model units. Agreement does not demonstrate general mesh convergence or fidelity to real materials.
- MECHANICAL: two-bar linear truss, displacements and force balance compared with an analytical reference; no panel structural calculation.
- ELECTRONIC: ideal 1 V RC circuit, scipy integration and exponential reference. No SPICE simulator installed or executed.
- ROBOTICS: educational planar-arm forward kinematics and finite-difference Jacobian comparison. No dynamics, collision, controller or hardware.
- MORPHOGENESIS/META: 32³ sampled gyroid isosurface via marching cubes, open mesh without wall thickness or effective properties. OBJ derived from JSON geometry. No dispersion or mechanical metamaterial homogenization calculation.
- DIGITAL TWIN: static geometry, dimensions, CAD and experiment manifest. No interactive rendering, SCORDALUS connection or physical synchronization.
- EVOLUTION: not implemented. BIOSYNTHESIS remains unequipped. No biological transfer has been validated.

## Data and limits

`BENCHMARK_OFFLINE.json` contains actual computed results; `examples/lot14/` retains the synthetic mesh and scene. `virtual.labs.v1` records source references and numerical environment. Byte-level reproducibility is tested only within the same environment; library versions and architectures can change rounding. `virtual_ledger` stores results and residues idempotently; the historical TERRIL consumer is not connected. Integrity checks are neither signatures nor physical validation. Numerical discrepancies are retained; invalid input stops execution. No deployment, external service, SPICE solver, robotics engine or evolutionary optimization is claimed.
