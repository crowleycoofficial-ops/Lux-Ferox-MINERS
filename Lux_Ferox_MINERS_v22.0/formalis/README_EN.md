# FORMALIS — Lot 36 / MINERS v4.5

Offline exact algebra and dimensional-analysis laboratory for nine fixed specimens. Rational coefficients and integer monomial exponents are normalized exactly; negative powers require explicit nonzero assumptions. SI dimensions use kg,m,s,A,K,mol,cd; temperature quantities are differences, not affine Celsius coordinates.

## Run

From the package root (Python 3.10+ with inherited dependencies):

```sh
python -m formalis examples/lot36/request.json
python -m formalis.demo
python -m unittest discover -s tests -p test_formalis.py -v
```

Only `fixed_civil_v1` can be selected. No external expression parser or execution of user-supplied code.

## Method

Check the dimensions of each scalar ODE right-hand side and time scale. Apply the declared substitution y=x/S and τ=t/t_s, producing t_s f(Sy)/S. Expand products, collect monomials, reduce rational coefficients and remove zero terms. Compare canonical lists exactly; SHA-256 serves as an index, not a proof. Nonzero assumptions are checked before cancellation. For the quadratic specimen S=1. The `formalis.report.v1` report, rejections and scope notes are stored in NIDUS; the demo verifies replay and idempotence using a temporary database.

| Specimen | Time scale | Normalized RHS |
|---|---|---|
| Passive cooling and reordered cooling | C/G | -y |
| RC discharge | R Cap | -y |
| Abstract decay and expanded decay | 1/k | -y |
| Quadratic decay | 1/k | -y² |
| Constant-input thermal model | C/G | -y+q/(GS) |
| T+G | — | Dimension rejection |
| Division by C without assumption | — | Nonzero assumption missing |

Seven normalized specimens, two rejections, 21 pair comparisons, ten equal pairs and three canonical classes. See `BENCHMARK_OFFLINE.json` for exact representations, assumptions, comparisons and persistence receipts.

## Scope

Exact equivalence of the declared normalized scalar right-hand sides only. Scales and substitutions are manually specified, not discovered. No general theorem prover, arbitrary expression API, PDEs, transcendental identities, polynomial denominator handling, affine-unit conversions or automated solver transfer. Matching normalized initial conditions and compatible domains are needed to transfer solutions, and physical units must be restored. Equal mathematical forms do not establish physical identity. HEURISTICA is inherited, but cross-model numerical result reuse is not implemented. No physical validation, network use or deployment. Complexity is bounded by the fixed catalogue, not by a general-purpose symbolic input engine.
