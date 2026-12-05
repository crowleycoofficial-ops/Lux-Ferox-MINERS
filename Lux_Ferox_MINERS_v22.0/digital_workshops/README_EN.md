# DIGITAL WORKSHOPS — lot 13, v2.2

Offline civil insulation panel prototype. Fully replay the upstream stock and forge before consuming the expected forge outbox rows. The outbox remains read-only. Receipts are stored separately and keyed by source message and report; replay with identical parameters is idempotent. File and database writes are not a distributed transaction; replay after interruption.

From the package root (Python 3.10+ and inherited dependencies):

```sh
python -m digital_workshops.demo --output demo-workshops
python -m unittest discover -s tests -p test_workshops.py -v
python -m digital_workshops --db stock.db --snapshot ID --request examples/lot12/request.json --forge forge-output/HASH.json --outbox forge-outbox.db --output workshop-output --ledger receipts.db --cells 8
```

Replace ID and HASH with actual upstream identifiers. MECHANICA exports a square two-phase parametric SCAD geometry (mm), layered in the thickness direction or side by side. MATERIA retrieves declared phase properties and biomimetic references. PHYSICA solves ideal steady scalar 1D conduction using a cell-centred finite-volume scheme and exact rational tridiagonal solution, with perfect contact and independent parallel columns. METROLOGIA compares the original analytical prediction, flux balance and mesh refinement. FABRICA accounts for phase volumes and masses only. LOGICA checks upstream replay and artifact integrity. ELECTRA, AUTOMATA, BIOSYNTHESIS and MORPHOGENESIS are catalog entries only.

The synthetic benchmark produces three geometry sources, three model checks and nine preserved residues, with zero new receipts on identical replay. Three example SCAD files were exported to envelope STL with OpenSCAD 2021.01; see CAD_PROBE.json. STL does not retain phase identities. No structural, physical or manufacturing validation; maturity remains T0. No network test, deployment, actual production or automatic legacy TERRIL consumer. No general geometry or multiphysics solver. Costs, manufacturing energy and waste remain unknown. Manifest provides integrity, not authenticity.
