# 96 — RESOLUTIO MULTISCALA

Temporal comparison, not spatial mesh refinement. Select the smallest admissible resolution with an exact bound <= 0.25 K before computing the reference output. Two shared Laplacian applications. Thirty cases: 8 with two steps, 8 with four steps, 14 with eight steps, 160 applications versus 240. On 24 inherited cases: 126 versus 140 in lot 93. Independent reference comparison follows selection. TIMING.json includes bound costs, warm and cold cache. These costs can outweigh savings. Persistence and verification costs are excluded. The report retains reference fallbacks and scope limitations.

Synthetic thermal benchmark, equal capacities, fixed conductances, no physical validation or energy measurement.

`python -m resolutio_multiscala.campaign`

`python -m resolutio_multiscala.timing`

`python -m unittest discover -s tests -p test_resolution_campaign.py -v`
