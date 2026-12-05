# FORMALIS — Lot 36 / MINERS v4.5

Laboratoire hors ligne de normalisation algébrique exacte et d'analyse dimensionnelle de neuf spécimens fixes. Les coefficients sont des fractions rationnelles; les monômes peuvent avoir des exposants entiers négatifs sous des hypothèses explicites de non-nullité. Les dimensions sont les sept exposants SI dans l'ordre kg,m,s,A,K,mol,cd. Les températures représentent des différences, non des coordonnées Celsius affines.

## Exécution

Depuis la racine du paquet (Python 3.10+ avec dépendances historiques) :

```sh
python -m formalis examples/lot36/request.json
python -m formalis.demo
python -m unittest discover -s tests -p test_formalis.py -v
```

La requête sélectionne uniquement `fixed_civil_v1`. Aucun parseur d'expressions externes ni exécution de code fourni par l'utilisateur. L'AST interne est une représentation structurée, et non un programme Python à évaluer.

## Méthode

1. Vérifier l'homogénéité dimensionnelle du second membre de chaque EDO scalaire et l'unité de l'échelle de temps.
2. Appliquer le changement déclaré y=x/S, τ=t/t_s; le second membre adimensionnel est t_s f(Sy)/S. Les dénominateurs doivent être des monômes non nuls sous les hypothèses déclarées. Pour le cas quadratique, S=1.
3. Développer, agréger les monômes, réduire les coefficients rationnels et supprimer les termes nuls. Comparer les listes canoniques exactes. L'empreinte SHA-256 indexe la représentation et ne remplace pas la comparaison algébrique.
4. Conserver les rejets et les hypothèses. Le rapport `formalis.report.v1` est persisté dans NIDUS via `FormalisWorld`, avec reçu idempotent et rejeu. Le démonstrateur utilise une base temporaire.

| Spécimen | Échelle de temps | Second membre normalisé |
|---|---|---|
| Refroidissement passif | C/G | -y |
| Refroidissement réordonné | C/G | -y |
| Décharge RC | R Cap | -y |
| Décroissance abstraite | 1/k | -y |
| Décroissance développée | 1/k | -y |
| Décroissance quadratique | 1/k | -y² |
| Thermique avec apport constant q | C/G | -y+q/(GS) |
| Addition T+G | — | Rejet dimensionnel |
| Division par C sans hypothèse | — | Rejet, non-nullité non établie |

Résultats : 7 spécimens normalisés, 2 rejetés, 21 paires comparées, 10 paires égales; 3 classes canoniques. Voir `BENCHMARK_OFFLINE.json` pour les expressions et les hypothèses, les 21 comparaisons, les résidus et le reçu de persistance.

## Périmètre et limites

La normalisation est exacte pour ces expressions déclarées. Les échelles et substitutions ne sont pas découvertes automatiquement. Il n'y a pas de preuve générale sur les EDP, fonctions transcendantes, dénominateurs polynomiaux, domaines singuliers, conditions initiales ou équivalence d'unités affines. Une même EDO adimensionnelle ne rend pas les phénomènes physiques identiques. Pour transférer une solution, les conditions initiales normalisées et le domaine doivent aussi correspondre; les grandeurs physiques doivent être reconstruites avec leurs échelles. Les méthodes d'HEURISTICA peuvent éclairer ce transfert, mais aucune sélection automatique ni réutilisation intermodèle de résultats numériques n'est implémentée ici. Pas de validation physique, de réseau ni de déploiement. Les limites de complexité reposent sur le catalogue fixe; l'algèbre interne n'est pas une API ouverte à des arbres arbitraires.
