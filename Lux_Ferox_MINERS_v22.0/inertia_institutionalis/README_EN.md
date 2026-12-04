# INERTIA INSTITUTIONALIS — lot 140

The same HAZARD_1_8 posterior feeds three decision policies. Initial action low; switch only if the expected reduction in misclassification loss strictly exceeds c in {0, 1/4, 3/4}. Ties retain the previous action. Common evaluation loss is errors + 1/4 × switches, including the first switch. Abstract costs, no economic calibration. Myopic policy, not generally finite-horizon optimal. 8 × 3 × 256 evaluations.

## Reproduction

```sh
python -m unittest discover -s tests -p test_plasticitas141_campaign.py -v
python -m plasticitas_epistemica.campaign
```

`BENCHMARK_OFFLINE.json` : exact rational results.

See / voir `examples/lot138/NEUROSCIENCE_METASCIENCE.md` for bibliographic motivation and limitations.
