# BLAST FURNACE — lot 08 / v1.7

Deterministic offline structured fusion. Input: `concentrate.v1`; output: content-addressed `furnace.v1`. Eligible exact groups become unverified technology primitive candidates. Evidence, evidence status, constraints, measurements and required checks remain attached. Distinct locators do not establish study independence.

## Run

```sh
python -m pip install -r requirements.txt -r industrial_mining/requirements.txt
python registry.py ingest examples/lot08/demo.batch.json --store ./demo-registry
python -m blast_furnace pipeline --registry-store ./demo-registry --concentrates ./concentrates --output ./fusion --declarations examples/lot08/declarations.json --outbox ./recovery/furnace.sqlite3
python -m blast_furnace verify ./fusion/HASH.json ./concentrates/HASH.json --declarations examples/lot08/declarations.json
python -m unittest discover -s tests -v
sha256sum -c SHA256SUMS.txt
```

Replace each HASH with the corresponding filename digest. All examples are synthetic. Existing snapshots: `python -m blast_furnace run path.json --output ./fusion [--declarations path.json] [--outbox ./recovery/furnace.sqlite3]`. Without declarations, only basic primitives, families, lexical review and inherited residues are produced. `pipeline --mining-store` may include pending documentary tasks.

## Declaration contract

`furnace.declarations.v1`: exactly `schema`, `ports`, `equations`, `dependencies`. At most 500 entries per list. `record_id` is the canonical record SHA-256. `pointer` is a declared, not independently verified, source location. Ports: `record_id`, `direction` (input/output), `quantity`, `domain`, `conditions`, `unit`, `minimum`, `maximum`, `pointer`; decimal bounds as strings. Comparison requires identical normalized quantity/domain/conditions, compatible dimensions and overlapping normalized intervals. This is a review candidate, not proven interoperability. Equations: `record_id`, `scope`, `coefficients`, `constant`, `pointer`; affine convention sum of rational coefficients times **dimensionless variables** plus constant = 0. Variables and scope must have identical definitions and normalization. Exact rational proportionality detects equivalence up to a nonzero scalar; no general symbolic solver. Dependencies: `record_id`, `requires_record_id`, `relation`, `pointer`; declared directed edges and cycle review. Unknown, duplicated or quarantined references fail closed. Unresolved declarations with known non-quarantined references become residues. No new proof or causal conclusion is inferred.

## Circular flow and limits

`--outbox` writes an idempotent SQLite queue `furnace_outbox` with canonical hash keys, separates residues from pending documentary tasks, and excludes quarantine. The lot 06 recovery consumer does not yet read this new queue. The snapshot is atomically written before the outbox transaction; reruns recover safely. Integrity checks cover canonical encoding, record/task hashes and recalculated concentration, but cannot independently establish provenance authenticity without original stores (`pipeline`). SHA-256 manifest is not a signature. No new network collection, LLM invocation, deployment, execution of source code, industrial validation or general semantic reasoning. Limits: 1,000 records/tasks, 64 MiB input/output, 500 declarations per kind, 5,000 edges; larger inputs need partitioning. See the French guide for full details.
