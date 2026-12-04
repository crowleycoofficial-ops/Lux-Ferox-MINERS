# TECH FORGE — lot 12 (v2.1)

Offline deterministic civil design prototype. It transforms a building insulation request into concepts and workshop work packages from a verified TECH STOCKPILE snapshot. No concept is certified or ready for manufacture.

## Reproduction
From the package root (Python 3.10+ and inherited dependencies):

```sh
python -m tech_forge.demo
python -m unittest discover -s tests -p test_forge.py -v
python -m tech_forge --db stock.db --snapshot ID --request examples/lot12/request.json run --output forge-output --outbox forge-outbox.db
python -m tech_forge --db stock.db --snapshot ID --request examples/lot12/request.json verify forge-output/HASH.json
```

Replace ID with an existing stock snapshot identifier (see `stockpile/README_EN.md`) and HASH with the returned digest. The demo creates and removes its own temporary synthetic stock. The CLI uses an existing persistent stock.

## Contracts and functions
`forge.request.v1`: purpose `civil_building_insulation`, exact stock conditions, area m², thickness grid in m (1–32 distinct positive values), maximum panel areal conductance W/(m² K), maximum mass kg. Rational numbers are strings. An example is included. Only model-feasible alloys within the same stock snapshot are selected, with properties linked to the same parent version, matching units and conditions. The index is verified and entries reconstructed from immutable content. This does not scientifically validate property values.

`forge.v1` contains the request, concepts with versioned references, Pareto IDs, dossiers, residuals and metrics. `forge.dossier.v1` includes functions, architecture, phase volume BOM, declared biomimetic references, unknown resources, assumptions, MECHANICA/MATERIA/PHYSICA/FABRICA tasks and verification plans. Pareto minimizes upper conductance, upper mass and thickness simultaneously. BOM excludes waste and ancillary parts.

Ideal model: G/A = k/t, m = rho*A*t. Exact rational bounds are calculated for positive dimensions. Constraints use upper bounds. G/A is panel-only areal conductance, **not** a code-compliant U-value for the complete wall. Perfect contact, steady one-dimensional conduction; excludes thermal bridges, surface films, radiation, convection, moisture and supports. Phase properties are inherited synthetic model inputs, not measurements. Manufacturing costs and energy are unknown.

`forge.outbox.v1`: dossiers and residuals are separately written to a logically append-only SQLite table, with a content digest and PENDING state. Identical replay adds no rows. Dominated concepts remain available for other requests. Automated workshop/TERRIL consumers remain unimplemented. Snapshot and outbox are not a distributed atomic transaction; replay after interruption.

## Limits
256 concepts maximum per request, bounded exhaustive selection, no multiphysics, CAD, general solver, LLM or workshop execution. Resources and biological transfers are declarative. No live network validation, deployment, fabrication or physical validation. Manifest provides integrity, not authenticity. Tests and benchmark use fictional data. Inherited modules are unchanged.
