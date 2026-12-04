# FABRICABILITAS — lot 158 / v16.8

Fictional 100-panel dimensional benchmark per configuration. Nominal 50 mm, tolerance ±1 mm, bounded error ±0.2 mm. Accept if |offset|+0.2≤1; reject if |offset|−0.2>1; otherwise quarantine. Fixed 20 offsets repeat: neither random sample nor actual process capability. A fictional 5 kg blank yields a 4 kg piece and 1 kg offcut. 75% of offcuts and 50% of rejects are recovery candidates only, not demonstrated recycling or revenue. Exact mass conservation. No process recipe, actual measurement, thermal performance qualification or certification.

`BENCHMARK_OFFLINE.json`

```sh
python -m unittest discover -s tests -p test_industrialisatio159_campaign.py -v
```
