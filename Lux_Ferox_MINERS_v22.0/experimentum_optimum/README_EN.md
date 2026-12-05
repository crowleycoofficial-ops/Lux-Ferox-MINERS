# Lot 134 — EXPERIMENTUM OPTIMUM (v14.4)

Exhaustive enumeration of 175 fixed allocations including the empty allocation, total nominal cost <=8, costs (1,1,2,2). Observations are conditionally independent fresh units; binomial counts suffice. Probabilities, posterior weights and expected MAP accuracy are exact; entropy is numerical. Information optima use a 1e-12 bit tie tolerance. Binary complementation and permutation explain X0/X1 ties. No adaptive design or access to an exact experimental law as an observation.

At budget 8, eight X draws yield 0.317056 bits and MAP accuracy 100533/262144 (38.35%). Six X draws plus one Y draw yield 0.283478 bits but 13749/32768 (41.96%), the best MAP accuracy in the benchmark. Balanced (2,2,1,1) gives 0.242402 bits and 429/1024. With uniform cost, 495 allocations are compared and an information optimum still uses eight X draws. The choice of metric changes the protocol. Costs are hypothetical; no physical generalization is claimed.

`python -c "from experimentum_optimum.engine import run; print(run())"`. See BENCHMARK_OFFLINE.json and examples/lot135/MAP_COMPARISON.json.
