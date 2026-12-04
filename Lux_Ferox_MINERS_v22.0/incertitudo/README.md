# INCERTITUDO — Lot 33 / v4.2

Laboratoire hors ligne de propagation d'incertitudes pour un spécimen thermique civil passif, homogène, sans actionneur. Le résultat étudié est l'excès de température après 1 800 s. C d'une capacité de 108–132 kJ/K et G de 72–88 W/K sont synthétiques, autour de 120 kJ/K et 80 W/K. T initiale 313 K, ambiance constante 293 K. Aucune mesure physique ni calibration.

## Méthodes

- INTERVALLUM : le rapport G/C et la constante de temps C/G ont des bornes rationnelles exactes. La solution 20 exp(-1800 G/C) est monotone en G/C ; ses bornes sur le rectangle sont évaluées en flottants, sans arrondi dirigé ni garantie d'encadrement machine. Le rectangle constitue une enveloppe commune, éventuellement trop large pour une dépendance particulière.
- PROBABILITAS / CORRELATIO : uniformes marginales fictives ; tirages indépendants, rangs identiques (G et C proportionnels dans ce cas particulier), rangs opposés. Les deux variables d'un couple peuvent dépendre l'une de l'autre ; les couples sont tirés indépendamment dans le modèle. Graines déterministes ; les tailles 256, 1024 et 4096 réutilisent les préfixes des mêmes suites. Les quantiles interpolés sont descriptifs, non des intervalles de confiance ni des mesures du réel. L'erreur type de la moyenne estime uniquement l'erreur d'échantillonnage sous ces hypothèses.
- PROPAGATIO : appel à `cybernetica.engine.transition` sans apport de chaleur, comparé à la solution analytique et au bilan énergétique. Les deux expressions utilisent le même modèle physique, pas deux validations physiques indépendantes.
- SENSIBILITAS : dérivées locales et élasticités au point nominal ; pas d'indices globaux de Sobol.
- SCALA VERITAS : Euler explicite au point nominal, 8, 32, 128, 512, 2048 pas. L'erreur de discrétisation est comparée séparément à la dispersion des résultats lorsque les entrées varient. Ni cette dispersion ni le budget logique ne dictent l'arrêt d'une recherche. Aucun gain CPU ou énergétique mesuré.
- TERRIL : hypothèses non calibrées et distinction des erreurs conservées. Toutes les observations générées figurent dans le rapport. Pas de filtrage des conclusions.

## Exécution

À la racine du paquet, avec les dépendances des modules hérités disponibles :

```sh
python -m incertitudo examples/lot33/request.json
python -m incertitudo.demo
python -m unittest discover -s tests -p test_incertitudo.py -v
```

Le contrat `incertitudo.report.v1` comporte les paramètres, observations, bornes, métriques, raffinement et résidus. `IncertitudoWorld` étend `MultiscalaWorld`, sauvegarde les rapports par empreinte et vérifie leur rejeu. Le démonstrateur utilise une base temporaire, neuf branches et un budget logique de 10 000 par branche. Coût déclaré : nombre de tirages + 2728 pas Euler ; les vérifications et les coûts physiques ne sont pas inclus. Le rejeu d'un résultat existant effectue une vérification par recalcul. Pas de réseau ni matériel raccordé. Pas de solveur multi-échelle incertain général ni de calibration statistique à ce stade.
