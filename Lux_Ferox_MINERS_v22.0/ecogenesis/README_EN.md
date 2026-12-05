# ECOGENESIS — lot 19 (v2.8)

First discrete civil industrial-metabolism model: synthetic paper-material flows, linear versus circular comparison, stocks, recovery and residues. Coefficients are fictional, not industrial process instructions. No chemistry or actual thermodynamics is simulated. Costs are nominal units, not joules; ticks are logical, not seconds.

## Reproduce
From the package root with inherited dependencies installed:

```sh
python -m ecogenesis compare examples/lot19/request.json
python -m ecogenesis demo work/eco19
python -m ecogenesis verify work/eco19/eco.sqlite3
python -m unittest discover -s tests -p test_ecogenesis.py -v
```

The demo requires a fresh directory. `EcoWorld` extends `ResearchWorld` without changing inherited modules. `run_eco(branch, expected, parameters)` returns a receipt, report hash and new head. Parameters are bounded; no external code is executed. `verify_eco()` replays reports and verifies inherited SYNAPSE memory. Reports are content-addressed entities, not NOMOS solver results. Identical experiments on a branch are reused at no extra compute cost. Forks are counterfactual experiments, not physical duplication of resources.

## Semantics
Operations use start-of-tick resources; outputs are available on the following tick. Production has priority for shared energy; recovered feed is used before virgin feed. These deterministic policies are not a global scheduling optimum. All five material stocks are nonnegative and sum to the initial mass. Nominal costs are transferred to a spent counter, which is not a physical energy conservation law. Scrap, terminal residues and remaining recovered stock are referenced in TERRIL without double-counting. Remaining recovered stock is available; no recovery path is modeled for terminal residues.

Benchmark: initial 1000 g, 100 nominal units, 12 ticks, production and recovery capacities of 2 and 3 batches per tick. Linear: 800 g product, 200 g scrap, cost 40. Circular: 880 g product, 55 g residue, 45 g unused recovered stock, 20 g virgin, cost 66. 120 g recovered feed actually reused. Two branches, three states, two reports, no replay cost. No physical validation.

## Limitations
Fixed two-operation network; no schedule optimization, physical energy model, economics, autocatalysis, biological populations, niches, agents, automatic STOCKPILE exchange or historical TERRIL consumer. No real machine, deployment or external network. Outputs are computed hypotheses on fictional data. Resource accounting, constitutive models and physical validation remain distinct.
