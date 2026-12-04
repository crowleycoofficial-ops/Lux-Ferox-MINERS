# 47 — EPISTEME

Five manually specified claims over four benchmark files from lots 42–45: two supported, two contradicted, one not established. Status is conditional on the fixed model and declared predicates. NOT_ESTABLISHED is not falsity. References are verifiable against the frozen corpus, not evidence of physical measurement. No general theorem prover or automated truth ranking.

## Reproduction

```sh
python -m revalorisatio.campaign
python -m unittest discover -s tests -p test_archive_review.py -v
```

`BENCHMARK_OFFLINE.json` — fixed offline result. `examples/lot48/REPORT.json` — composite persistent replay report.
