# COMPUTATIO — lot 27 (v3.6)

Offline benchmark restricted to civil greenhouse thermal observations from CYBERNETICA. Compares sequential calls, threads, cold and warm caches. Full reports are stored under a SHA-256 key derived from the model, validated parameters and implementation/runtime fingerprint. Deduplication is exact and local to a batch. Output order and result hashes are preserved. Failed numerical checks are not cached. Integrity mismatches abort reuse; hashes are unsigned and do not protect against a party able to rewrite both payload and digest.

```sh
python -m computatio examples/lot27/request.json --mode sequential
python -m computatio examples/lot27/request.json --mode cached_threads --cache ./thermal-cache.db
# Repeat previous command for warm cache.
python -m computatio examples/lot27/request.json --benchmark
python -m unittest discover -s tests -p test_computatio.py -v
```

Benchmark: 24 requests, 8 distinct configurations, 180 steps per solve. Five independent repetitions per strategy; median wall and process CPU times include hashing and cache operations, excluding initial cache setup. Python allocations are measured in separate tracemalloc runs, not RSS, native or GPU memory. CLI returns report hashes; full reports remain in SQLite in cached modes. No electrical energy or financial cost measured. Small benchmark results do not generalize to larger solvers. Python threads do not guarantee speedup. Runtime fingerprint does not guarantee bit-identical cross-platform results.

Limits: 64 requests, 4 threads, 4096 entries; no automatic eviction or byte quota. Concurrent independent batches may duplicate work. Fingerprint is conservative but does not close the entire dependency or environment graph. No automatic integration with other modules, NIDUS, legacy TERRIL or LLMs; no network, deployment or hardware. Distinct experiments are not removed and scientific results are not changed. Invalid inputs and failures propagate to the caller, without automatic failure archival.
