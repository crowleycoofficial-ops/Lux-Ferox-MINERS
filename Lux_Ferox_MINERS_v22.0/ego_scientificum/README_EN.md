# EGO SCIENTIFICUM — lot 139

Belief revision in eight fixed binary regimes. STATIC uses likelihood ratios 3 or 1/3; ANCHOR_LOW starts at P(high)=1/10. ASYM_LOW replaces 1/3 with 1/9, ASYM_HIGH replaces 3 with 9. Path weights are independent of the rule: each observation matches its latent state with probability 3/4. Posterior ties receive half credit. 8 × 4 × 256 exact evaluations. Mirror controls exchange labels. No human calibration.

## Reproduction

```sh
python -m unittest discover -s tests -p test_plasticitas141_campaign.py -v
python -m plasticitas_epistemica.campaign
```

`BENCHMARK_OFFLINE.json` : exact rational results.

See / voir `examples/lot138/NEUROSCIENCE_METASCIENCE.md` for bibliographic motivation and limitations.
