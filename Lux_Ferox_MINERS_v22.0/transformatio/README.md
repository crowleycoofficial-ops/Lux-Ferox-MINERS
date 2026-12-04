# 104 — TRANSFORMATIO

Calcul dans la base de Krylov par récurrence des coordonnées, puis reconstruction exacte. En cas d’absence de relation, développement binomial de A^3 et cinq pas directs. Les coûts comptent les applications du Laplacien, pas toutes les opérations.

Exécution depuis la racine : `python -m demonstratio.campaign` ; tests : `python -m unittest discover -s tests -p test_composita105_campaign.py -v`. Benchmark hors ligne, aucune validation physique, aucune preuve Lean/Rocq.
