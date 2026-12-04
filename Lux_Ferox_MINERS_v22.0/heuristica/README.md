# HEURISTICA — Lot 35, v4.4

Banc hors ligne fixe de refroidissement passif civil, reprenant les trois hypothèses d'INVENTIO (C,G) et deux instants (600 et 1800 s). Pas de génération de code ni de commande de matériel.

## Exécution

```sh
python -m heuristica examples/lot35/request.json
python -m heuristica.demo
python -m unittest discover -s tests -p test_heuristica.py -v
```

Le modèle est y'=-(G/C)y, y=T-Tamb, y(0)=20 K. Quatre familles : exponentielle analytique, Euler explicite, Runge-Kutta classique d'ordre quatre, Taylor tronqué calculé en fractions rationnelles. La référence Decimal à 70 chiffres est comparée aux prédictions d'INVENTIO, dont l'empreinte est conservée. L'erreur maximale concerne les six observations. Les trois seuils illustratifs sont 0,1 K, 0,001 K et 10^-6 K. La borne de Taylor concerne la troncature exacte, pas la conversion finale en float. La référence Decimal n'est pas une preuve par arithmétique d'intervalles.

`heuristica.report.v1` contient les prédictions, erreurs, bilans et compteurs séparés (évaluations du second membre, appels exp, termes de série). Le bilan est une identité de comptabilité thermique, pas une validation physique indépendante. Les 13 variantes sont conservées dans des branches NIDUS séparées. La vérification relance les méthodes ; les coûts logiques ne sont pas des mesures CPU.

`BENCHMARK_OFFLINE.json` contient également la médiane de 25 mesures CPU par méthode/résolution (six calculs par mesure), hors persistance, comparaison Decimal et calcul de provenance. Le temps inclut la construction des fractions et des résultats de `solve`. Il dépend du matériel et de Python. Aucune mesure énergétique. Pas de sélection automatique générale ni de solveur symbolique général. Les paramètres et seuils sont synthétiques, aucune validation physique. Les tests hérités restent présents.
