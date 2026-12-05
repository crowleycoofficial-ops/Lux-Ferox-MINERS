# 130 — CAUSALITAS

Quatre modèles causaux binaires fixes. U uniforme sur {0,1}, R uniforme sur {0,1,2,3}, indépendants. V=1 si R=0. DIRECTUS: X=U, Y=X XOR V. COMMUNIS: X=U, Y=U XOR V. INVERSUS: Y=U, X=Y XOR V. MONOTONUS: X=U; Y=0 si R=0, 1 si R=3, X sinon. Les huit couples (U,R) ont chacun une masse 1/8. Les quatre lois observationnelles sont identiques.

Exécution : `python -m contrafactualis.campaign`. Tests : `python -m unittest discover -s tests -p test_causal132_campaign.py -v`. Banc abstrait fini, sans mesure CPU, acquisition externe, ni validation physique.
