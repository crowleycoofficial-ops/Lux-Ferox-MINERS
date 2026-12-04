# AUTONOMIA COLLECTIVA — lot 22 (v3.1)

Bounded digital workcell organization laboratory for NOOSPHERA's fixed graph of 24 civil insulation calculations. No LLM agents, networking, hardware control or arbitrary job execution. Findings are conditional on the ideal thermal model.

## Reproduction (from repository root)

Dependencies are those in `virtual_labs/requirements.txt`.

```sh
python -m autonomia_collectiva run examples/lot22/request.json
python -m autonomia_collectiva compare examples/lot22/request.json --seeds 0 1 2 3 4 5 6 7 8 9
python -m autonomia_collectiva demo work/lot22
python -m autonomia_collectiva verify work/lot22/collectiva.sqlite3
python -m unittest discover -s tests -p test_collectiva.py -v
```

The demo directory must be fresh. `run` and `compare` accept only the closed `policy seed budget rounds outage` contract. Comparison runs all four policies with and without unavailability of workcell 0 in rounds 3–5; the included benchmark uses 10 paired seeds. Four workcells, 40 nominal cost units, up to 10 rounds. Costs are fictional, stationary, workcell- and niche-specific; a fine mesh adds one unit. They measure neither energy nor runtime. All policies use the same resources and dependencies. Claims are sequential, with no duplicate solver calls; numerical calculations use an actual ThreadPoolExecutor of at most four threads. This is not a distributed system or evidence of speedup. Availability is simulated, not a real fault.

Policies: `central` (greedy baseline with known costs, not a global optimum), `fixed` (deliberately mismatched preferences), `fixed_aligned` (fixed preferences aligned with known costs), `adaptive` (mean nominal observed costs per workcell and niche, stimulation and 20% exploration). Adaptation changes neither code, solvers nor capabilities; cost profiles remain stationary. Analytical and mesh-refinement checks gate success. Exceptions and unresolved tasks become residues. Results, histories and observed costs persist in NIDUS; replay checks hashes and reports. Logical replay charges no additional cost but repeats calculations. No statistical inference or physical validation. The graph is fixed, new niches are not created, and the historical TERRIL is not fully integrated.

`BENCHMARK_OFFLINE.json` includes 80 comparison rows, four summarized branch reports, a replay receipt and integrity checks. The unfavorable outcome for adaptation relative to informed baselines is retained. The experiment is descriptive: informed baselines have additional cost knowledge; comparison against mismatched preferences does not establish general superiority of adaptation.
