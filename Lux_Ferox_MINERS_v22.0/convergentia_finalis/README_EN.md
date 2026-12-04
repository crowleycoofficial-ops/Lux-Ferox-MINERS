# CONVERGENTIA — lot 208

The package name `convergentia_finalis` preserves the historical `convergentia` module. Closed catalogue of 36 engines, lots 172–207. `replay(lot)` recomputes the benchmark and compares local canonical JSON digests with the archived reference. JSON representations are normalized. The logistics ledger is replayed in a temporary SQLite database, with no physical stock.

`MagnumWorld.run_convergentia208(branch, expected)` requires a valid lot-177 report with its inherited linkage. It atomically persists 36 benchmark objects, a convergence report and three methodological residues in one new state. Reuse is idempotent and free of additional state or budget consumption. Budget units are abstract, not currency. `verify_convergentia208()` checks the inherited chain and recomputes benchmarks; `verify_history=False` skips the full historical semantic replay.

This is benchmark persistence, not unified operational orchestration. Acquisition, inventory and physical experiments remain separate. No knowledge promotion, network calls or hardware commands.
