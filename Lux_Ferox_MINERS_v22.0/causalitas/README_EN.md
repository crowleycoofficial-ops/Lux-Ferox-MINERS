# 130 — CAUSALITAS

Four fixed binary structural models. U uniform on {0,1}, R uniform on {0,1,2,3}, independent. V=1 when R=0. DIRECTUS: X=U, Y=X XOR V. COMMUNIS: X=U, Y=U XOR V. INVERSUS: Y=U, X=Y XOR V. MONOTONUS: X=U; Y=0 when R=0, 1 when R=3, X otherwise. Each of the eight (U,R) pairs has mass 1/8. All four observational distributions coincide.

Run: `python -m contrafactualis.campaign`. Tests: `python -m unittest discover -s tests -p test_causal132_campaign.py -v`. Finite abstract benchmark; no CPU benchmark, external acquisition or physical validation.
