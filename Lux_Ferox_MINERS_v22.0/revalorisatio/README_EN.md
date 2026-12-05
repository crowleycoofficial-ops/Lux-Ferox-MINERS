# 48 — REVALORISATIO

Two targeted reuses: check the mode-4 counterexample on 72 and 144 cells and measure representation sizes for three archived fields. All six signs agree with the continuum reference; an independent scalar formula agrees within 3.56e-15. Dense format: 48 doubles, 384 bytes. Indexed format: one index byte and eight value bytes per distinct sample, no headers, implicit periodic endpoint: 396, 396 and 72 bytes. Decoding and interpolation are checked at the original sample positions. No general compression or CPU savings claim, nonlinear rerun or physical measurement.

## Reproduction

```sh
python -m revalorisatio.campaign
python -m unittest discover -s tests -p test_archive_review.py -v
```

`BENCHMARK_OFFLINE.json` — fixed offline result. `examples/lot48/REPORT.json` — composite persistent replay report.
