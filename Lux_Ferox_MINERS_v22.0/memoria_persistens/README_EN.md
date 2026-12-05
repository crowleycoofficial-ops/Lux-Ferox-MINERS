# 79 bis — MEMORIA PERSISTENS (v9.1)

ACTUM is an immutable SHA-256-addressed checkpoint in NIDUS, for two fixed rational recurrences (Euler and RK4, h=1/16, y'=-y, y(0)=1). Steps 0, 8, 16 and 32 retain the method, version, assumptions, result, dependency and status. The two final steps are complete only for this horizon. The rejected quadratic mapping is retained.

`python -m calculus_veritas.campaign` creates a temporary world, records steps 0 and 8, forks a historical branch, reopens SQLite and extends main to 32. 16 then 48 recurrence updates, repeat 0; verification is separate and not included in this counter. Inspect `examples/lot81bis/WORLD.sqlite3` with `ActumWorld(path).catalogue()` or `.catalogue('checkpoint8')` and `.verify_actum()`.

Transactions and references are local. Only the fixed checkpoints are supported; no general semantic index, network, marketplace or decentralized storage. The historical branch retains four partial checkpoints and the rejection. A hash is neither a signature nor a mathematical proof. See BENCHMARK_OFFLINE.json for objects and counters.
