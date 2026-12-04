# 94 — CERTITUDO NUMERICA

Three exact rational bounds against the eight-step discrete reference. Ten fixed graphs and three profiles, 78 admissible pairs. Steps m=2,4,8 are allowed only if m >= maximum degree. The telescoping bound is (8-m)/(16m) times the infinity norm of L²v. Spectral bounds use Bernstein enclosures of the residual and its quotient by z², with 32 subintervals per spectral interval. Squared Euclidean norms are computed per connected component to avoid rounding. No additional certified approximations over the telescoping bound.

Synthetic thermal benchmark, equal capacities, fixed conductances, no physical validation or energy measurement.

`python -m resolutio_multiscala.campaign`

`python -m resolutio_multiscala.timing`

`python -m unittest discover -s tests -p test_resolution_campaign.py -v`
