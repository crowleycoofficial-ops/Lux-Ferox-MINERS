# NOOSPHERA — lot 21, v3.0

Headless computational scientific coordination prototype. Fixed benchmark: 12 synthetic civil insulation panel configurations, each with two mesh resolutions (24 tasks, 12 dependencies). Observations are actually computed using `thermal.panel.v1` (lot 16), with analytical checks and coarse/fine comparison. Failed checks prevent dependent tasks from becoming ready. Graph, inputs and observations are retained without physical validation.

## Comparison

Four policies: `central` (global duplicate-free selection), `random` (uniform choices from the same start-of-round state), `stigmergic` (trace-weighted choices with soft niche affinity and 20% uniform exploration), `stigmergic_claim` (same rules with exclusion of previously claimed tasks within the round). The last policy simulates sequential claims; it is not a distributed protocol or genuinely concurrent workers. Traces retain 85% intensity per round; success reinforces dependents by 120, capped at 1000. Weight floor 10. Observations persist after trace extinction. Signals describe needs, not scientific truth.

Budget: one nominal proposal slot including collisions; at most one solver call per task per experiment. Slots are neither CPU seconds nor joules. Coordination, network and synchronization overheads are excluded. The comparison combines different reservation rules and does not isolate the effect of hierarchy perfectly. All policies use identical inputs and task catalog. Benchmark: 10 paired seeds (0–9), budget 24, 4 logical workers, at most 12 rounds. Persistent demonstration branches use seed 42. This sample does not establish a general result about collective intelligence.

## Reproduction

From the package root, with virtual laboratory dependencies installed:

```sh
python -m noosphera run examples/lot21/request.json
python -m noosphera compare examples/lot21/request.json --seeds 0 1 2 3 4 5 6 7 8 9
python -m noosphera demo work-lot21
python -m noosphera verify work-lot21/noo.sqlite3
python -m unittest discover -s tests -p test_noosphera.py -v
```

Demo needs a directory without an existing database. Four reports and unresolved tasks are stored in separate NIDUS branches. Verification checks objects, replays reports and validates TERRIL references. Replay consumes CPU even if logical debit is zero. No LLM, network, agent-supplied code execution, equipment control, arbitrary model discovery or continuous autonomous execution. Unexpected solver exceptions abort the run; no automatic recovery. No general knowledge graph, evolving niches or STOCKPILE reinjection. Synthetic values only; no physical validation. Claims are local to the model; SQLite persistence is centralized.
