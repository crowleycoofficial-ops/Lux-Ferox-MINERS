# ENERGIA — lot 24, v3.3

Offline benchmark for idealized low-temperature heat recovery in a civil building. No equipment connection or industrial sizing. Three policies: `baseline` (ideal electric resistance heating), `direct` (simultaneous recovery), `storage` (recovery and ideal fixed-temperature thermal storage).

## Reproduction
From the package root, with previous lots' dependencies installed:

```sh
python -m energia compare examples/lot24/request.json
python -m energia demo work/energia24
python -m energia verify work/energia24/energia.sqlite3
python -m unittest discover -s tests -p test_energia.py -v
```

The demo directory must be fresh. `run` also accepts the request file. `EnergiaWorld` extends `CyberWorld` and persists states and reports in SQLite. Logical cost counts intervals, not physical energy. Replay verifies the report without debiting new logical cost. TERRIL retains unmet demand, rejected heat and losses.

## Model
Profiles contain integer joules per interval, not power. Temperatures are in K. Direct recovery requires source temperature strictly above demand temperature. Storage is an ideal isothermal reservoir at demand temperature. Losses are an integer fraction per interval, rounded down; changing time step without recalibration changes the model. Available heat first serves simultaneous demand, then storage. Stored heat serves remaining demand before electricity. No heat pump, flow rates, kinetics, equipment cost or general optimization.

At each step: source + electricity + initial storage = delivered heat + rejected heat + losses + final storage. Demand = delivered heat + unmet demand. Heat Q exchanged at constant reservoir temperature T has exergy Q(1-T0/T). Electricity is treated as pure work. Rejected heat and losses ultimately equilibrate with environment T0; computed exergy destruction applies to that expanded system including dissipation, not recoverable exergy at intermediate points. Reports retain exact rational fractions plus floating-point approximations in J. No independent physical validation.

## Synthetic benchmark
8 one-hour intervals; reference 293 K, source 333 K, demand 313 K; 7 kWh heat available, 6.5 kWh demand, 2 kWh storage with 2% loss per interval. Ideal electricity: 6.5 / 4 / 2.097615833 kWh (baseline/direct/storage). Demand met in all cases. Integer balances are exact. These are not predictions for a real building.

## Limitations
Profiles are not derived from CYBERNETICA yet: persistence integration only. ECOGENESIS/BIOSPHERA nominal units are not converted to joules without physical data. No multiport network, electrical storage, general converter or deployment. Real thermal recovery requires heat transfer models and measurements. Rejected heat remains research data, not an automatically usable resource.
