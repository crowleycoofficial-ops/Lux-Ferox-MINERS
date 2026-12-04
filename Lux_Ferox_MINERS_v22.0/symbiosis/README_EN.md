# SYMBIOSIS — lot 29 / v3.8

## Purpose
Offline civil heat-cascade demonstrator. A declared fraction of outward heat exchange from the idealized CYBERNETICA greenhouse is offered to the synthetic low-temperature auxiliary service of MATERIA PRIMA through ENERGIA. ORGANUM assembles the accounts, INFORMATIO encodes the same observations, COMPUTATIO shares the physical calculation, and NIDUS preserves branches and residues.

## Run
From the package root (Python and inherited dependencies):

```sh
python -m symbiosis run examples/lot29/request.json --cache ./sym-cache.db
python -m symbiosis demo ./sym-demo
python -m symbiosis verify ./sym-demo/symbiosis.sqlite3
python -m unittest discover -s tests -p test_symbiosis.py -v
sha256sum -c SHA256SUMS.txt
```
Use a fresh demo directory. All commands are local, without external services or hardware. `BENCHMARK_OFFLINE.json` contains five variants, receipts and verification.

## Contract and model
`request.json` contains `organum` (existing contract) and `collection_permille` (two integers from 0 to 1000). The material heat source template must be `[0,0]` before derivation. Its two intervals must cover exactly the CYBERNETICA horizon, each an integer multiple of the thermal step. The port carries joules at a declared temperature. Only positive outward exchange is eligible, when collection temperature is above ambient and no higher than both interior endpoint temperatures. The offered fraction is rounded down to integer joules. All three comparison variants share the same source; ENERGIA determines use according to its policy. A no-collection reference is also retained.

Global thermal balance:

`greenhouse heating + auxiliary electricity = greenhouse internal energy change + unoffered signed greenhouse exchange + auxiliary delivered heat + rejected heat + storage loss + final storage`.

The ENERGIA port balance is exact integer arithmetic; greenhouse and coupled thermal balance use floating point. Sorting electricity belongs to total electricity but not the thermal balance because its dissipation is unmodeled. Environmental exchange is signed. Residues are references, not extra stocks. `symbiosis.report.v1` references engine reports and the ORGANUM assembly by SHA-256. Full replay recomputes each distinct thermal configuration once, then reconstructs the derived reports.

## Reference results
Two hours, 120 steps of 60 s; 92,160 J offered in the first hour and none in the second. Auxiliary demand is 40,000 J then 8,960 J. Auxiliary electricity: 48,960 J (baseline), 8,960 J (direct), 0 J (storage). Storage case: 32,160 J rejected, 400 J storage loss, 10,640 J final stock. Absolute global thermal residual about 9.32e-10 J. Five branches share one production solve; verification performs another. The under-budget variant records its shortfall without pretending the physical process ran.

## Limits
Synthetic, no physical validation. Collection fraction is a declared availability assumption, not computed exchanger efficiency. Greenhouse exchange is assumed unchanged: no thermal feedback or changed boundary conditions. Availability is aggregated over each interval with idealized intra-window availability. The 283 K auxiliary service is a low-temperature abstraction, not an industrial sorting specification. No equipment sizing, flow rates, mass transfer, collection parasitics or general multiport network. Savings are conditional, not predicted real savings. No global exergy balance. The electric ceiling flags insufficiency without scheduling actual resources. Local cache, no deployment. TERRIL retains references, without automatic reinjection into historic stocks.
