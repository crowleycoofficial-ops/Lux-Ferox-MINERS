# Lot 81 — CALCULUS COMMUNIS

54 requests: three domains × two methods × three step sizes × three horizons. All modes return identical values and units, checked by direct integration in physical coordinates (independent RK4 stages). Updates: 1008/336/192; cached values: 0/18/198. The latter is not a byte count. TIMING.json: seven rotating samples of twelve batches, CPU and wall time, prebuilt keys, cold cache each batch, allocation and output conversion included. FORMALIS catalog, key construction and I/O excluded. Baseline is repeated recurrence, not direct exponentiation or the analytic solution. Timing depends on hardware; no energy measurement. Exact results describe the discretization, not the continuous model. Deterministic report excludes timing and preserves limitations in TERRIL. NIDUS stores the report, not the cache itself.

From the package root:

```sh
python -m calculus_communis.campaign
python -m unittest discover -s tests -p test_common_calculus.py -v
```

`BENCHMARK_OFFLINE.json` : deterministic report / rapport déterministe.
