# CORPUS SCIENTIFICUM — Lot 100

Frozen inventory of 99 benchmarks and 18 historical v10.9 reports. SOURCES.json contains paths and raw-byte hashes. run() checks each hash and extracts metadata only. query(report, term) searches paths and schema names, not semantic content. Files remain the source of truth; integrity does not establish scientific validity.

```sh
python -m emergentia_scientifica.campaign
python -m unittest discover -s tests -p test_synthesis102_campaign.py -v
```
