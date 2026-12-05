# DEVIATIO — Lot 143

Three likelihood families on 256 eight-bit sequences: stable (two equiprobable states), single change (six equiprobable regimes), independent fair noise. The first two assume 3/4 reliability. MAP uses equal family priors. CHANGE/max(STABLE,FAIR_NOISE) is compared to thresholds 1, 2 and 4. Every sequence has positive probability in every family; thus the mechanism is never identified with certainty. This is a retrospective, not online, detector.

Run: `python -m memoria_adaptiva.campaign` (full NIDUS replay). Targeted tests: `python -m unittest discover -s tests -p test_metacognitio144_campaign.py -v`. JSON reports contain exact fractions as strings.
