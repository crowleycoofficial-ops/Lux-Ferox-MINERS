# REPRESENTATIO — lot 62 (v7.1)

Compare five rotation/reflection-invariant representations: cardinality, largest circular gap between consecutive points, sorted multiset of four gaps, autocorrelation, and the complete canonical class. Gaps are measured in discrete positions and sum to twelve.

`partition((name, ...))` groups classes sharing a signature; `metrics()` computes signature count, singleton classes, largest group size, entropies and unique reconstruction probability. Two distinct priors: uniform over 29 classes and uniform over 495 labelled subsets. The latter weights classes by orbit size. For deterministic Y=f(X), H(X)=H(Y)+H(X|Y). Entropies use floating point; partitions are exact.

Signature counts: 1, 7, 15, 28, 29 respectively. Autocorrelation leaves H(X|Y)=2/29 bit under uniform classes and 48/495 bit under uniform labelled subsets. These are averages over observations, not universal loss measures. The homometric group alone retains one bit of ambiguity under both priors.

No storage or CPU benchmark, no neural performance claim. Priors are not estimated from historical data. See `BENCHMARK_OFFLINE.json` and `python -m complementaritas.campaign`.
