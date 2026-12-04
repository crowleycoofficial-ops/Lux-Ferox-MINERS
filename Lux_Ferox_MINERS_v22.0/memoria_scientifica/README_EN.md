# 46 — MEMORIA SCIENTIFICA

Frozen v5.4 corpus: 40 benchmark files, 175 explicit residue occurrences, 115 distinct contents. References carry the relative path, file SHA-256, JSON pointer and canonical value digest. Occurrences are preserved; repetition does not establish independent evidence. Coverage excludes records outside the selected benchmark files and residues not represented by explicit residue arrays. No network or external acquisition.

## Reproduction

```sh
python -m revalorisatio.campaign
python -m unittest discover -s tests -p test_archive_review.py -v
```

`BENCHMARK_OFFLINE.json` — fixed offline result. `examples/lot48/REPORT.json` — composite persistent replay report.
