# Lot 16 — NIDUS FEROX (v2.5), headless kernel

Local experimental kernel with no renderer, avatars or graphical engine. NIDUS FEROX is a working name. SQLite holds canonical JSON content-addressed with SHA-256: objects, immutable states and named branches. Rendering, if added, will consume state rather than define it. Lots 01–15 are preserved.

## Reproduction

Use Python 3.10+ and the inherited dependencies, including `requirements.txt` and `virtual_labs/requirements.txt`.

```sh
python -m pip install -r requirements.txt -r virtual_labs/requirements.txt
python -m nidus_ferox.demo --output ./work-lot16
python -m nidus_ferox --db ./work-lot16/nidus.sqlite3 head main
python -m nidus_ferox --db ./work-lot16/nidus.sqlite3 head alternate
python -m nidus_ferox --db ./work-lot16/nidus.sqlite3 verify
python -m unittest discover -s tests -p test_nidus.py -v
```

The demo requires a fresh database. To run individual experiments, use `python -m nidus_ferox --db world.sqlite3 init`, then `head main`, `run main <head digest> examples/lot16/jobs.json --workers 2`. `fork`, `inspect`, `catalog`, `import-morphology` and `verify` expose state, models and objects. Python `World` also provides `transfer` for material accounting. No network, LLM, cloud or rendering required. No arbitrary code from source documents is executed.

## Scope

- WORLD / ENTITY: content-addressed snapshots, parent states and referenced entities. Imports the packaged synthetic lot 15 report, mesh and OBJ with digest verification. All 40 genomes and 31 residues are available by reference; the failed mesh check is retained. Import does not validate physical performance.
- NOMOS / AXIOM: closed registry of three bounded models, units, assumptions and logical costs: 2D conduction (lot 14 solver), parameterized RC (SciPy integration), and geometry regrading (lot 15). Not a universal physics registry or arbitrary interpreter.
- CHRONOS: logical transition counter, branching from historical states and reopening stored states. RC uses physical seconds internally; the logical counter is not synchronized physical time. No general temporal coupling.
- EXPERIMENT MANAGER: batches of 1–16 experiments, up to four threads, input validation, atomic compare-and-swap branch commit. Concurrent branch changes reject a stale commit; already computed work is not recovered. Identical jobs including failed jobs are cached per branch; retry policies and cross-model-version cache migration are not implemented. Threads share memory; no process isolation, guaranteed speedup or permanent scheduler.
- OIKOS: fixed logical budget units, not joules or money; budgets inherit per branch, not globally pooled. Synthetic integer gram transfers with exact conservation. No physical energy or manufacturing model.
- VERITAS: analytical checks and geometric replay, all marked `physical_validation=false`. No physical calibration, general statistical uncertainty propagation or proof of real-world fidelity.
- TERRIL: imports residues and retains execution failures/discrepancies. Regrading examines all lot 15 lineages. Automatic STOCKPILE reinjection and unified historical queue consumption are pending.
- SYNAPSE / SCALA / NEXUS / ECOGENESIS: pending. No active LLM agents, multiscale/multiphysics coupling, dynamic ecological environment, universal physics simulator, robot hardware connection, deployment or network validation.

## Integrity

`verify` checks stored object hashes, inherited canonical serialization, state links, references and basic invariants. It is not a signature, authenticity proof or protection against a privileged administrator rewriting the database. Whole-state snapshots are copied on transitions; production-scale storage and indexing are pending. Objects are limited to 16 MiB. Benchmark wall times are local observations, not industrial throughput. Manifest excludes its own entry; previous archives are unchanged. No scientific maturity promotion.
