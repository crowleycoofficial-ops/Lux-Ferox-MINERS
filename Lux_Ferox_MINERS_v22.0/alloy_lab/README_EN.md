# ALLOY LAB — Lot 10 / v1.9

Deterministic recombination of `refinery.v1` into `alloy.v1`. Lot 08 interface overlaps are retained as composition hypotheses, along with port references, profile IDs and checks. No match proves physical compatibility. Input snapshot hashes and record identifiers preserve indirect provenance; the CLI replays lots 08 and 09 before generating outputs.

## Civil design benchmark

The only quantitative model implemented is an ideal two-phase thermal laminate for building insulation. For phase-1 volume fraction f, parallel conductivity = f k1 + (1-f) k2; series conductivity = 1/(f/k1+(1-f)/k2). Density is volume weighted. Positive declared intervals are propagated exactly by monotonicity using rational arithmetic. Assumptions: steady scalar conduction, homogeneous phases, perfect contact, no convection, radiation or voids. Bounds are not probabilities or confidence intervals. Example inputs are fictitious, not measurements validated by the linked records.

Bounded enumeration of fractions and orientations; reject candidates whose upper bounds exceed constraints; compute the Pareto front minimizing upper conductivity and density among feasible candidates. These objectives are study-specific. No evolutionary optimizer, finite element solver, CAD geometry, general metamaterial model or multiphysics simulation. Biomimetic links preserve a profile, its gaps and verification tasks, not demonstrated transfer. Other families need additional models.

## Reproduction

From the project root (Python 3.10+ and inherited dependencies, including PyMuPDF and Tesseract for document tests as described in previous guides):

```sh
python -m alloy_lab.demo
python -m unittest discover -s tests -v
sha256sum -c SHA256SUMS.txt
```

For refinery snapshots:

```sh
python -m alloy_lab run REFINERY_JSON FURNACE_JSON CONCENTRATE_JSON --furnace-declarations examples/lot08/declarations.json --refinery-declarations examples/lot09/declarations.json --declarations examples/lot10/declarations.json --output work/alloys --outbox work/outbox.db
python -m alloy_lab verify REFINERY_JSON FURNACE_JSON CONCENTRATE_JSON ALLOY_JSON --furnace-declarations examples/lot08/declarations.json --refinery-declarations examples/lot09/declarations.json --declarations examples/lot10/declarations.json
```

Use the original declarations for each snapshot; omit arguments for empty declarations. Without ALLOY declarations only interface composition hypotheses are generated. Limits: 32 studies, 256 variants total, 64 MiB snapshot, no automatic partitioning. Rejected variants, biomimetic gaps and inherited residues go to an idempotent SQLite `alloy_outbox` distinct from quarantine; automatic consumption remains open. Candidates remain T0. SHA-256 checks integrity, not authenticity. Live validation, skill invocation and deployment remain open.
