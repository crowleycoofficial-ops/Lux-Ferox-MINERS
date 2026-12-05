# 132 — CONTRAFACTUALIS

Pour chaque observation (X,Y), filtrer les huit unités exogènes compatibles, puis appliquer do(X=1-X) à ces mêmes unités et recalculer Y. Ne pas rééchantillonner le bruit. Les modèles directs ont les mêmes lois interventionnelles, mais P(Y(0) != Y(1)) vaut 1 pour XOR et 1/2 pour MONOTONUS. Bornes de Fréchet: si p0=P(Y(0)=1), p1=P(Y(1)=1), alors |p1-p0| <= P(Y(0)!=Y(1)) <= min(p0+p1,2-p0-p1). Elles sont atteintes par les deux modèles directs pour p0=1/4, p1=3/4. Les modèles sont construits, non inférés.

Exécution : `python -m contrafactualis.campaign`. Tests : `python -m unittest discover -s tests -p test_causal132_campaign.py -v`. Banc abstrait fini, sans mesure CPU, acquisition externe, ni validation physique.
