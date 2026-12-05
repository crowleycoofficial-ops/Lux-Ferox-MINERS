# Lot 78 — OECONOMIA COMPUTATIONALIS (v8.7)

Five floating-point Python kernels with identical output shape (200 pairs per batch of eight trajectories). Errors are measured against the rational reference; implementations are checked against their rational counterparts. All loops perform one additional update after the last returned sample. Timing is separate: 11 repetitions of 300 batches per method, rotating order, initial warm-up, process CPU and wall clock. No I/O inside timed loops. Measurements are machine-dependent, excluded from deterministic replay, and do not measure energy consumption.

| Method | Median CPU µs/batch | Median wall µs/batch | Max local error K |
|---|---:|---:|---:|
| local | 25.559 | 25.564 | 1.77635684e-15 |
| modal | 20.082 | 20.088 | 1.77635684e-15 |
| mean | 10.425 | 10.430 | 12 |
| switch_1K | 20.159 | 20.164 | 0.949148692 |
| switch_0_1K | 22.440 | 22.444 | 0.0924881596 |

Replay: `python -m oeconomia_computationalis.campaign`. Timing: `python -c "from oeconomia_computationalis.engine import benchmark; import json; print(json.dumps(benchmark(),indent=2))"`. Delivered timings are in `TIMING.json`. Mean-only is faster but loses local information; switching checks may erase computational savings. No deployment.
