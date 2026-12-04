# CIRCUITUS EPISTEMICUS — lot 206

`session(truth, resources, available)` runs only the synthetic bench, debits resources and hashes the report. `verify` replays the full report; `external_review` examines unverified external observations, declared independence and a prescribed bound, without merging them with the synthetic log or promoting knowledge. No physical instruments or validation.

Benchmark: `BENCHMARK_OFFLINE.json`.

```sh
python -m examples.lot207.benchmark
python -m unittest discover -s tests -p test_autonomia207_campaign.py -v
```
