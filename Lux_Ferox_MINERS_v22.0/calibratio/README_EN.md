# CALIBRATIO — Lot 142

Exact calibration over equally weighted fixed regimes. Ten bins are [j/10,(j+1)/10), with the last including 1. ECE sums absolute differences between probability mass and truth mass per bin. Exact-probability grouping avoids cancellation across distinct values. Zero ECE does not imply resolution or accuracy. The posterior refers to the current hidden state after observation, not a future forecast.

Run: `python -m memoria_adaptiva.campaign` (full NIDUS replay). Targeted tests: `python -m unittest discover -s tests -p test_metacognitio144_campaign.py -v`. JSON reports contain exact fractions as strings.
