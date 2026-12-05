# POLYPHONIA — lot 115

Compares the five lot-114 heuristics to two fixed portfolios: four specialized profiles (polyphony), or radical and critic (contrast). Strict round robin, duplicate removal before spending a trial. Nested budgets 4, 8, 12, 16; 24 seeds per corpus. 1,344 panels, 13,440 selections, 997 repeated proposals skipped. Exact outcomes are reused from the 108 historical graphs, not independent experiments.

From the root:

```sh
python -m fecunditas.campaign
python -m unittest discover -s tests -p test_polyphonia117_campaign.py -v
```

`BENCHMARK_OFFLINE.json` — deterministic report.
