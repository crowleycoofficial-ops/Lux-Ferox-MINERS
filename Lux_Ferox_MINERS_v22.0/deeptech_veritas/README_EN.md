# 90 — DEEPTECH VERITAS

Exact conservation checks, case qualification, failures retained in TERRIL and NIDUS replay. Separate float64 timing on twelve held-out cases with prebuilt matrices and coefficients; fitting, storage and verification excluded. No energy measurement or physical validation.

```sh
python -m deeptech_veritas.campaign
python -m unittest discover -s tests -p test_twin_campaign.py -v
```

`BENCHMARK_OFFLINE.json` · `examples/lot90/REPORT.json` · `deeptech_veritas/TIMING.json`
