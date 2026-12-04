# Lot 133 — QUAESTIO OPTIMA (v14.3)

Quatre modèles finis du lot 132, prior uniforme. Les bras X0/X1 observent Y après clamp de X ; Y0/Y1 observent X après clamp de Y. Chaque résultat est binaire. La probabilité de chaque résultat et le posterior sont calculés en Fraction ; seule l'entropie utilise des logarithmes flottants. L'observation passive a un gain nul car les quatre lois conjointes sont identiques. Une observation X apporte 0,04879494 bit, une observation Y 0,03587988 bit. Les coûts nominaux 1 et 2 ne sont ni des mesures CPU ni des mesures d'énergie.

Exécution depuis la racine : `python -c "from quaestio_optima.engine import run; print(run())"`. Voir BENCHMARK_OFFLINE.json.
