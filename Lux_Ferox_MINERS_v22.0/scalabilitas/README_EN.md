# SCALABILITAS — lot 159 / v16.9

Nine fixed annual cases: three fictional lines and three pairs of scheduled starts and demand. Starts capped by capacity; sales capped by acceptance and demand. Nominal annual fixed and per-start variable cost; fictional price EUR 24. All started units charged, including unsold output, with no inventory or residue credit. Surplus is modeled revenue less costs, not net profit. No financing, taxes, depreciation, demand forecast or investment recommendation. Annual scenarios do not numerically carry forward the four-week logistics stock; they reuse the fabrication balance.

`BENCHMARK_OFFLINE.json`

```sh
python -m unittest discover -s tests -p test_industrialisatio159_campaign.py -v
```
