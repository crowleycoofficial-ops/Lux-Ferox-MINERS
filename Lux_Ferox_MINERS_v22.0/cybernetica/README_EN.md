# CYBERNETICA — lot 23 (v3.2)

## Scope
Offline physical control of an ideal civil greenhouse. A setpoint is a model parameter, not a rule for accepting scientific findings. All trajectories, including unfavorable results, are retained. No hardware control, external connection, agent modification or filtering of scientific conclusions is implemented.

## Model
C dT/dt = P - G(T-Ta), C in J/K, G in W/K, P in W. Ambient temperature and power are held constant per interval. Exact analytical transition under these assumptions, analytical integral of heat loss and energy balance check. Four policies: constant power, hysteresis thermostat, proportional with nominal feedforward, PI with conditional integration. Illustrative, untuned gains. Metrics measure sampled tracking errors (not continuous time within band), injected heat and power changes. Injected heat in kWh is not necessarily actual electrical consumption.

## Execution
From package root, with previous dependencies installed:

```sh
python -m cybernetica compare examples/lot23/request.json
python -m cybernetica demo work/cyber23
python -m cybernetica verify work/cyber23/cyber.sqlite3
python -m unittest discover -s tests -p test_cybernetica.py -v
```

The demo requires a fresh directory without an existing database. All four branches share a starting state. Replay is verified by recalculation; no new logical units are charged, but CPU time is used. Out-of-band tracking residues are recorded in TERRIL. Kernel budgets remain nominal and distinct from simulated joules. The historical NOMOS registry is unchanged; CyberWorld integrates the extension with NIDUS.

## Limits
Synthetic parameters, lumped thermal model, no sunlight, humidity, sensor noise, actuator lag or physical network. No general stability proof, system identification, real calibration, optimal control or deployment. Comparisons are conditional on scenario and gains. Energy balance checks analytical model consistency; tests also compare three transitions against an independent SciPy integration. The 50 random configurations are balance checks, not physical experiments.
