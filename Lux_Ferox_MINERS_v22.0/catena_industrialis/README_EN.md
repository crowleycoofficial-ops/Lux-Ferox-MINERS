# CATENA INDUSTRIALIS — lot 157 / v16.7

Four-week fixed simulation: 100 blanks/week demand, 50 starting blanks, two fictional receipt allocations (100/0 and 60/40). Three cases: normal, primary outage in weeks 2–3, shared outage in weeks 2–3. Unfilled demand is backlogged; missed receipts are not recovered. Nominal prices EUR 8/9 per 5 kg blank. Receipt cost excludes opening inventory and shortage cost. No live vendor, order, acquisition optimizer or purchase. Results: 400/400 normal; 250/330 primary outage; 250/250 shared outage. Stock and demand identities are checked.

`BENCHMARK_OFFLINE.json`

```sh
python -m unittest discover -s tests -p test_industrialisatio159_campaign.py -v
```
