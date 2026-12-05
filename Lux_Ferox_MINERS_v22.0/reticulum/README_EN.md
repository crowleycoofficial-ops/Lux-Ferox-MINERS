# RETICULUM — Lot 30, v3.9

Offline educational civil heat accounting for two services: the paper/glass sorting auxiliary heat service from MATERIA PRIMA and a fictitious second building load. Two hourly windows. SYMBIOSIS derives the source from CYBERNETICA; COMPUTATIO shares the thermal report. An independent (`baseline`) SYMBIOSIS reference is required; its auxiliary electricity is replaced rather than double-counted.

## Reproduce

From the package root, with the inherited dependencies installed:

```sh
python -m reticulum run examples/lot30/request.json --cache /tmp/reticulum-cache.sqlite3
python -m reticulum demo /tmp/reticulum-demo-new
python -m reticulum verify /tmp/reticulum-demo-new/reticulum.sqlite3
python -m unittest discover -s tests -p test_reticulum.py -v
sha256sum -c SHA256SUMS.txt
```

Use a new directory for the demo. Three predefined topologies (`isolated`, `direct`, `buffered`) and three scenarios (`normal`, `buffer_outage`, `limited_backup`) yield nine persistent branches and replay-verified reports. The Pareto comparison is descriptive over the three fixed alternatives, minimizing backup electricity, unmet demand, and nominal buffer capacity; it is not a general optimizer. Operational receipts are separate from scientific results.

## Contract and limitations

`reticulum.report.v1` records upstream hashes, directed integer-joule transfers, demand, direct delivery, discharge, backup electricity, unmet demand, storage, and node/window balances. The extended thermal ledger includes greenhouse internal energy change and remaining boundary exchange but excludes sorting electricity dissipation. Ambient exchange is not an available stock. Residues are referenced in NIDUS, not automatically reinjected into the historic TERRIL engine. Information representations refer to the shared thermal report.

Transfer losses, storage capacity and losses, and the second load are fixed synthetic assumptions. Storage is idealized at service A temperature (at least 280 K), while service B is at 280 K. Intra-window availability is idealized and the service order is fixed (A then B). Buffer outage prevents charge/discharge in window two without deleting the stored heat; losses continue. Ideal resistive backup is bounded by the declared limit, and by 10 kJ/window in the limited-backup scenario. The overall electricity budget only flags infeasible plans. Material results are plans, not actual transformations. Exact accounting does not validate real heat exchangers or storage devices. No pressure, flow-rate, mass-transfer, pump, feedback, physical validation, equipment sizing, automated topology generation, external actuation, LLM or deployment.
