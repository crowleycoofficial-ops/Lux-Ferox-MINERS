# PRESSIO — Lot 118

Replays the 336 maximal lot-117 panels at 4/8/12/16 units under two tariffs: one per trial or 1+ceil(edge count/3). Stops at the first unaffordable trial without skipping. Costs are hypothetical, not CPU or energy measurements.

```sh
python -m perturbatio.campaign
python -m unittest discover -s tests -p test_pressio120_campaign.py -v
```

Benchmark: `BENCHMARK_OFFLINE.json`.
