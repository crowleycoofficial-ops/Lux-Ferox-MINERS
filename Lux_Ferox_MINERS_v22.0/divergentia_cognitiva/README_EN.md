# DIVERGENTIA COGNITIVA — lot 113

Five static heuristics on the same two corpora. RANDOM shuffles; CLASSICUS prefers regularity then connectivity; MAD SCIENTIST prioritizes density distance from half then degree spread; FALSIFICATOR prioritizes degree variance; TRANSVERSALIS round-robins strata (edge count, connectivity, regularity). No outcome labels are consulted by selection. Eight distinct selections per panel, 24 order seeds per corpus. Seeds are not independent scientific experiments. Corpus construction and ordering costs are not measured.

```sh
python -m ignis_scientificus.campaign
python -m unittest discover -s tests -p test_ignis114_campaign.py -v
```
