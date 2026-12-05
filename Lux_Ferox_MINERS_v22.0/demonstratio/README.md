# 105 — DEMONSTRATIO

Vérification de 15 relations et restes polynomiaux par division longue indépendante, des 42 sorties par solveur direct, et des cinq invariants. 133 applications contre 336, dont 96 contre 288 sur 36 cas historiques. Le coût CPU de reconnaissance reste supérieur à celui du solveur direct sur ce banc. Rapport NIDUS déterministe et chronométrage distinct.

Exécution depuis la racine : `python -m demonstratio.campaign` ; tests : `python -m unittest discover -s tests -p test_composita105_campaign.py -v`. Benchmark hors ligne, aucune validation physique, aucune preuve Lean/Rocq.
