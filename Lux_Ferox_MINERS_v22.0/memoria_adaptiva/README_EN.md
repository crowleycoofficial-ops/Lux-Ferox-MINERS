# MEMORIA ADAPTIVA — Lot 144

Six causal filters on twelve eight-observation scenarios. Window k resets to 1/2 and uses only k observations including the current bit. MIXTURE updates weights of three hazard models h=0,1/8,1/2 from predictive likelihoods with equal initial weights. All assume 3/4 observation reliability even in four new scenarios with true reliability 1/2 or 9/10. Counts are trajectory evaluations, not CPU measurements. Data are synthetic. State Brier scores the posterior against the hidden state; predictive Brier scores the forecast against the next observed bit. Groups have equal scenario weights.

Run: `python -m memoria_adaptiva.campaign` (full NIDUS replay). Targeted tests: `python -m unittest discover -s tests -p test_metacognitio144_campaign.py -v`. JSON reports contain exact fractions as strings.
