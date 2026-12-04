# MATERIA PRIMA — Lot 25 / v3.4

Offline material and energy balance prototype for a fictional civil dry paper, glass and other-material stream. No actual sorting machine or chemistry is modeled. Coefficients are synthetic declarations, not measurements. Prior lots remain unchanged.

## Run

From the repository root with the earlier Python dependencies installed:

```sh
python -m materia_prima compare examples/lot25/request.json
python -m materia_prima run examples/lot25/request.json
python -m materia_prima demo work/materia25
python -m materia_prima verify work/materia25/materia.sqlite3
python -m unittest discover -s tests -p test_materia_prima.py -v
```

Use a fresh demo directory. JSON reports are reproducible; no external service or equipment is operated.

## Contract and balances

`materia.report.v1` records inputs, declared routing, constituent masses in every bin, residues, energy in joules, the embedded ENERGIA report, assumptions and checks. Purity and recovery use exact rational numbers plus decimal approximations; an undefined ratio is null.

For each constituent c, m(c) = m(paper bin,c) + m(glass bin,c) + m(residue,c). Per-pass allocations round down to whole grams; remainders go into residue. The second pass processes only the first residue. Bin contaminants are quality observations, not additional mass to add to the inventory. No elemental or molecular changes are represented.

Sorting electricity and auxiliary heat are separately declared J/g coefficients. The planned mass determines the heat demand sent to the actual ENERGIA engine, using two intervals, an initially empty store and fixed temperatures. A cold source cannot directly supply the service. Material balances are conditional plans: unmet heat leaves predicted quantities visible, but marks the plan resource-infeasible. The heat service is a proxy, not a drying or equipment model. Sorting electricity and auxiliary electrical limits are separate; sorting motor heat dissipation is outside the thermal balance.

## Synthetic benchmark

| Metric | Single | Recirculation |
|---|---:|---:|
| Feed (g) | 1000 | 1000 |
| Correctly sorted mass (g) | 735 | 851 |
| Total bin mass (g) | 776 | 911 |
| Residue (g) | 224 | 89 |
| Sorting electricity (J) | 12000 | 14688 |
| Auxiliary heat (J) | 40000 | 48960 |
| Auxiliary electricity (J) | 0 | 0 |

The cold-source case (300 K for a 313 K demand) requires 48960 J additional electricity in recirculation. All three constituent balances and ENERGIA's balance close exactly. No physical validation is claimed. NIDUS stores residues and contaminant compositions; replay verifies reports with no additional logical budget debit. Historical TERRIL and STOCKPILE are not automatically fed.

## Scope

One or two passes; three fixed constituents; total feed 1 to 1,000,000 g. No kinetics, crystallography, phase transitions, chemical stoichiometry, equilibrium solver, general material network, optimizer or reciprocal thermal coupling. Model limitations are not general physical laws. Logical compute units are not joules. No deployment.
