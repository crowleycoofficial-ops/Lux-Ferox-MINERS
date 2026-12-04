# INFORMATIO — lot 26 / v3.5

Offline information-theory laboratory using synthetic civil thermal observations from CYBERNETICA. No physical sensors, network or external services.

## Reproduce

From the package root (Python 3.10+, inherited dependencies installed):

```sh
python -m informatio run examples/lot26/request.json
python -m informatio compare examples/lot26/request.json
python -m informatio demo ./information-demo
python -m informatio verify ./information-demo/information.sqlite3
python -m unittest discover -s tests -p test_informatio.py -v
```

The demo requires a directory without an existing information.sqlite3. Four branches share an initial state. `informatio.report.v1` preserves parameters, thermal report SHA-256, original Celsius observations, integer millidegree reference relative to 0 °C, decoded observations, sample times, hex payload, metrics and residues. Missing data are `null`, never imputed. Reports and residues are content-addressed; `verify_information` recomputes them and checks their presence. Replay does not debit new logical budget but uses CPU time. Inherited classes are unchanged.

## Models and limitations

- RAW: signed 32-bit little-endian integers, initially rounded to 1 mK. LOSSLESS: zlib level 6, lossless relative to integer reference, not original floating-point data.
- QUANTIZED: nearest multiple of quantum_mK, then zlib. Maximum theoretical error relative to original: quantum/2 + 0.5 mK. Python rounds ties to even. Errors measured directly against originals.
- ERASURE: independent pseudorandom sample erasures, explicit seed; one-byte mask per position and received integers. No real network simulation. Payload includes mask but excludes timestamps, JSON envelope and metadata.
- ENTROPIA: H(X) = -sum p(x) log2 p(x) from empirical frequencies. MUTUA: I(X;Y) = H(X)+H(Y)-H(X,Y), common 1 K bins, with erasure symbol for global metric. Received-only metric uses complete pairs. Neither channel capacity, temporal entropy rate nor causal information. Small-sample empirical estimates can be biased. Duplicate sensor is an exact copy, not independent replication.
- FIDELITAS: coverage, mean/max absolute error among received samples, and exact match with integer reference. Zero coverage yields undefined errors. Do not compare conditional errors without coverage.
- COMPUTATIO: logical sample count and separate CPU/wall timings in benchmark (30 run calls per method including thermal solver). Not joules, monetary cost or proof of general speed. Timing excluded from replayable reports.
- TERRIL: erased indices and quantization losses; original observations retained. No filtering of scientific conclusions, real multisensor fusion or automatic STOCKPILE reinjection. No physical validation. Full report storage is not reduced to payload size.

Bounds: 720 observations, quantum 1–2000 mK, erasure 0–1000 permille and 32-bit integer seed. Four strategies use the same thermal model but recompute it separately. One corpus, no independent statistical validation. Compare payload size, fidelity and coverage jointly.
