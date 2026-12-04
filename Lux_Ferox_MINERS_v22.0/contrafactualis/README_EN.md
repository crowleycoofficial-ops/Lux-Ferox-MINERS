# 132 — CONTRAFACTUALIS

For each factual (X,Y), filter the eight compatible exogenous units, then apply do(X=1-X) to those same units and recompute Y. Do not resample noise. The forward models have identical interventional distributions, but P(Y(0)!=Y(1)) is 1 for XOR and 1/2 for MONOTONUS. Frechet bounds: for p0=P(Y(0)=1), p1=P(Y(1)=1), |p1-p0| <= P(Y(0)!=Y(1)) <= min(p0+p1,2-p0-p1). Both endpoints are attained by the two forward models for p0=1/4, p1=3/4. Models are constructed, not inferred.

Run: `python -m contrafactualis.campaign`. Tests: `python -m unittest discover -s tests -p test_causal132_campaign.py -v`. Finite abstract benchmark; no CPU benchmark, external acquisition or physical validation.
