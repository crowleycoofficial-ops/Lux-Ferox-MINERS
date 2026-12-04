# ORGANUM — lot 28 / v3.7

Offline civil integration benchmark. A dry paper/glass sorting plan (MATERIA PRIMA) calls ENERGIA for auxiliary heat. A separate ideal greenhouse (CYBERNETICA) supplies observations shared by several INFORMATIO encodings through the COMPUTATIO cache. The two services share an accounting-only electrical cap; no physical heat link between greenhouse and sorting is assumed. No hardware, network, LLM agents, or deployment.

## Reproduction

From the package root, using the previous lots' environment:

```sh
python -m organum run examples/lot28/request.json --cache work/thermal-cache.db
python -m organum demo work/organum28
python -m organum verify work/organum28/organum.sqlite3
python -m unittest discover -s tests -p test_organum.py -v
sha256sum -c SHA256SUMS.txt
```

Use a new demo directory. Scientific `organum.report.v1` is independent of timings and cache state. Engine objects are content-addressed in NIDUS; the graph identifies provenance, and residues are references, never additional stocks. COMPUTATIO operational receipts are returned and saved in the JSON benchmark, not in NIDUS. Branch replay verifies objects and encodings without calling the solver; full scientific verification recomputes each distinct thermal dataset once and the material plans. The local cache is unsigned and does not protect against an adversary rewriting both database contents and hashes.

## Contracts and limitations

- Matter: integer grams, component-level balance, no mixing of alternative scenarios. Sorting is a hypothetical plan even when feasible under declared coefficients.
- Energy: sorting electricity + auxiliary electricity + greenhouse heat input (ideal resistance heating assumed). Recovered auxiliary heat is not added to electricity; embedded ENERGIA report is not counted twice. Separate service balances. The electricity sum is demand accounting, not grid simulation or global thermodynamic closure; no synchronization of horizons (2 h and 3 h), no sorting motor dissipation. Common cap flags insufficiency without altering outcomes or allocating resources.
- Information: 1–4 alternative encodings of the same report, not independent replications; payload sizes, not full storage. Losses and missing indices remain accessible.
- Computation: actual COMPUTATIO thermal cache, hash comparison. Cold/warm calls and CPU/wall timings in operational receipts; no conversion to joules or automatic sharing of other solvers. Logical branch charge is steps+2+encoding count, independent of heat or cache. The new `informatio.engine.run_from_thermal` adapter accepts an already checked, trusted report; historical `run` remains compatible. Hash integrity is not physical validation.
- TERRIL: references to existing residues and budget shortfall; no optimization, automatic historical TERRIL or STOCKPILE reinjection. No outcome filtering based on agreement with a hypothesis.

## Benchmark

4 branches, 16 equivalent thermal requests, 1 actual cold production solve and 0 in the other three branches, then 1 independent recomputation during full verification. See BENCHMARK_OFFLINE.json for masses, balances and receipts. 0 physical validations. Timings cannot be generalized to heavy systems.
