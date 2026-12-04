# CARTOGRAPHIA — lot 49 / v5.8

Offline mapping of the frozen v5.7 corpus: 43 benchmarks and 165 Python files from the corresponding 43 packages. `CORPUS_V57.json` records hashes for all 208 inputs. `engine.run()` produces separate static import and explicit evidence reference graphs. The AST analysis does not execute the inspected files. Each structured reference (file, JSON pointer, file and value digests) is resolved and checked. Transitive dependencies and mutually reachable components refer only to this selected import graph.

Results: 116 import edges, 160 sites, no cyclic group larger than one, 228 resolved explicit references to 224 distinct targets. Intra-package, relative, dynamic and out-of-corpus imports are omitted. Implicit references, bare hashes, textual citations and causal links are not inferred. This is neither a security audit nor an exhaustive software inventory, nor a measure of operational criticality or scientific independence.

From the root run `python -m lacuna.campaign` for the offline three-lot demo. Full results are in `BENCHMARK_OFFLINE.json`.
