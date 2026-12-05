# TECH STOCKPILE — lot 11 / v2.0

Persistent local versioned inventory. `stockpile.v1` stores full `refinery.v1` and `alloy.v1` snapshots after upstream replay through `alloy_lab.verify`. SHA-256 version identifiers cover payload, parent links and status. Hashes are not signatures or external evidence. The API is append-only, not tamper-proof against database administrators.

## Libraries

- `primitive`, `profile`, `material`, `topology`, `bio_pattern`, `model`, `property`, `interface`, `composition`, `alloy`, `resource`.
- Models, declarations, original evidence, conditions, bounds and checks are accessible through payloads and parent links. Undeclared numeric costs or resources are never invented; `resource` indexes textual constraints.
- Model-rejected variants, isolation and residues remain in full snapshots; they are not promoted to usable alloys. TERRIL consumption is not automatic. Incomplete profiles retain their explicit state.
- Search within a snapshot by exact family, text substring, kind, quantity, unit, conditions and exact rational bounds. Numeric queries require quantity, unit and conditions. The entire interval must meet requested bounds. No additional unit conversion or physical compatibility inference. Feasible dominated variants remain searchable.
- History uses upstream logical identifiers; new versions under the same identifier are retained. Changed upstream declaration identifiers are not presumed semantically identical. Queries do not mix snapshot versions.

## Execution

From the package root (Python 3.10+ with inherited dependencies):

```sh
python -m pip install -r requirements.txt
python -m stockpile.demo
python -m unittest discover -s tests -v
```

Replace paths with actual upstream snapshots:

```sh
python -m stockpile --db work/stock.db ingest ALLOY.json REFINERY.json FURNACE.json CONCENTRATE.json --fd examples/lot08/declarations.json --rd examples/lot09/declarations.json --ad examples/lot10/declarations.json
python -m stockpile --db work/stock.db search SNAPSHOT_ID --kind alloy
python -m stockpile --db work/stock.db search SNAPSHOT_ID --kind property --quantity conductivity_W_mK --unit 'W/(m·K)' --conditions 'synthetic steady state fixture' --maximum 0.13
python -m stockpile --db work/stock.db history primitive PRIMITIVE_ID
python -m stockpile --db work/stock.db snapshot SNAPSHOT_ID
python -m stockpile --db work/stock.db verify
```

`verify` checks hashes, rebuilds the index and compares entries, memberships and foreign keys. It does not scientifically validate materials; complete upstream replay occurs on ingestion and requires the original input files. Run `verify` before inventory exploitation. Keep upstream declaration files and snapshots separately for independent replay. Back up the database through the SQLite backup API or after a clean shutdown of writers (WAL).

## Limits

Local prototype: SQLite, SQL kind/identity index, Python text/property filtering; 50,000 entries per snapshot, 1,000 results per query and unchanged upstream limits. No semantic/vector index, live network validation, deployment, new solver or experimental certification. No automatic deletion or logical identity merging. The benchmark is entirely synthetic. Inventory is intended for civil research and design studies; models and documents are data, not executable commands.
