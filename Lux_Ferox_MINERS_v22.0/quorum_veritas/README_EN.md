# QUORUM VERITAS — lot 69 / v7.8

Comparison of honest, biased and missing readings and leave-lineage-out checks. A unique solution can be wrong; removing a lineage does not establish causality.

## Shared benchmark
Two unit-capacity cells, initial integer excess temperatures 0 through 8 K, discrete coupling g in {1/8, 1/4}. One step: A1=(1−g)A0+g B0, B1=g A0+(1−g)B0. Total is the sum of excess temperatures (numerically equal to excess energy in J for 1 J/K capacities). Gradient profile (6,4,1/4), uniform (5,5,1/4). No real inputs, external acquisition or physical validation. Eight readings are fixed mathematical functions; declared lineages do not prove experimental independence. The catalog is not continuous. Measurement bounds are deterministic, not probabilities.

## Execution
From the root: `python -m quorum_veritas.campaign` and `python -m unittest discover -s tests -p test_quorum_campaign.py -v`. Module report: `BENCHMARK_OFFLINE.json`. Composite report: `examples/lot69/REPORT.json`. NIDUS persistence verifies hashes, replay and residues. Verification incurs computation even on idempotent reuse.
