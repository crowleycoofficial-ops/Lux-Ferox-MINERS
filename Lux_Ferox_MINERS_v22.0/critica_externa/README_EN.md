# CRITICA EXTERNA — lot 149 (v15.9)

Fixed synthetic discrete thermal benchmark: normalized excess temperature, constant ambient. Eight predefined curves y(t)=Σ a_i r_i^t with a_i≥0, Σ a_i=1, 0≤r_i≤1. Iterative mode propagation cross-checks all 48 exact values. No physical measurement, dimensional time or hardware calibration.

Fit at t=0,1; evaluate at t=2,3,4,5. HOLD uses y0. LINEAR extrapolates y0+t(y1−y0). GEOMETRIC uses y0(y1/y0)^t. TWO_MODES fixes r=1/2,3/4; weights a=3y0−4y1 and b=y0−a; abstain if either is negative. Passive bounds: 0≤y(t)≤y0 and nonincrease. Mean absolute error is calculated over four test times and applicable cases only; unequal coverage matters.

Three curves share (1,5/8) but have different futures. No physical or statistical independence claimed. Deterministic code without new external dependencies. See `BENCHMARK_OFFLINE.json` for exact fractions and cases.
