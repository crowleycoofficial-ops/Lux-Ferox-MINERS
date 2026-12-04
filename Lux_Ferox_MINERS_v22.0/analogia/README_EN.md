# ANALOGIA — lot 37 / MINERS v4.6

Offline educational transfer lab for public, synthetic mathematical models. Experimental visibility conditions are not security boundaries. No classified data or external systems are involved.

Run from the root using the existing Python environment and dependencies:

```sh
python -m analogia examples/lot37/request.json
python -m analogia.demo
python -m unittest discover -s tests -p test_analogia.py -v
```

The only request is `{"suite":"fixed_public_v1"}`. Three existing HEURISTICA methods have fixed source domains: passive cooling (closed form), RC discharge (8-step RK4), abstract decay (32-step Euler). Five targets include quadratic decay and forced thermal dynamics as negative controls. FORMALIS supplies exact normalized expressions and assumptions; equality is checked on expressions, not hashes alone. The shared ODE is dy/dtau=-y, y(0)=1, with positive time scale. HEURISTICA is invoked with an equivalent rational rate and normalized initial amplitude. The target's own units and time scale are retained. The comparison uses a 70-digit decimal reference at tau=1/2,1,2, with an illustrative dimensionless absolute tolerance of 1e-6. Passing is not a uniform error guarantee.

| Visibility | Visible pairs | Eligible pairs | Qualified pairs | Qualified targets |
|---|---:|---:|---:|---:|
| Fragmented | 3 | 3 | 1 | 1/5 |
| Shared | 15 | 9 | 3 | 3/5 |

Same catalog, same criterion. Six additional eligible cross-domain pairings, including two qualified ones. Six incompatible pairs are not evaluated. Twenty-seven actual solver evaluations provide a common table, so this is not a CPU savings measurement. Maximum dimensionless errors: closed form 1.243e-17, RK4 1.086e-5, Euler 8.546e-3. Only the closed-form method meets the stated tolerance. No new method or physical discovery is claimed. No inference about actual restricted programs is supported.

`AnalogiaWorld` extends `FormalisWorld` with content-addressed reports, residue preservation, FORMALIS provenance and deterministic replay. One nominal budget unit is charged per new report; it is not measured CPU cost. Negative results remain in TERRIL. No physical validation, external search, network access, agent integration or deployment. Substitutions are predeclared, not inferred; partial analogy, composite model synthesis and integration into the historical STOCKPILE are future work.
