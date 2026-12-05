# MORPHODYNAMICA — Lot 31, v4.0

Laboratoire hors ligne de diffusion thermique passive sur quatre géométries fixes de neuf cellules : chaîne, anneau, grille 3×3 et trois rangées isolées. Les profils initiaux sont un gradient 0 à 8 K et un état uniforme à +4 K, relativement à 293 K. Chaque cellule a une capacité de 1 J/K, chaque liaison une conductance de 0,125 W/K, le pas vaut 1 s et le bord est isolé. Ce sont des paramètres synthétiques, pas des données d'un équipement.

## Modèle

L = D − A ; x(t+1) = (I − L/8)x(t). Les 32 pas Euler explicites sont évalués avec des numérateurs entiers et un dénominateur commun 8^t. La somme des excès de température et l'énergie excédentaire (36 J) sont exactement conservées. La matrice est symétrique et stochastique, d'où le principe du maximum et la non-augmentation de la variance. Le spectre est évalué par numpy.linalg.eigvalsh ; les valeurs propres sont arrondies à dix décimales. Une évaluation distincte via matrix_power vérifie le dernier état à 1e-10 K près, mais ne constitue pas un solveur physique indépendant ni une validation de la discrétisation temporelle.

## Exécution

Depuis la racine, avec les dépendances historiques installées :

```sh
python -m morphodynamica examples/lot31/request.json
python -m morphodynamica.demo
python -m unittest discover -s tests -p test_morphodynamica.py -v
```

Le démonstrateur crée une base SQLite temporaire et huit branches, via MorphodynamicaWorld, héritier de ReticulumWorld. Les résultats persistants sont indexés par empreinte et rejoués, les références disjointes restent dans TERRIL. Le rejeu d'une demande existante ne débite pas de nouveau budget logique mais vérifie le rapport en recalculant le modèle. Le budget 32 unités par expérience est conventionnel et non une mesure CPU. Les résultats exacts sont conservés sous forme de chaînes décimales pour les grands entiers. Des variations numériques entre bibliothèques peuvent affecter l'identité binaire des champs flottants lors du rejeu interplateforme.

## Limites

Les topologies n'ont pas le même nombre de liaisons (6, 8, 9 ou 12) et donc pas le même budget total de conductance. Ne pas interpréter la comparaison comme une optimisation à coût égal. Pas de modification dynamique du graphe, de réseau externe, d'analyse de percolation statistique ni de transitions critiques, de couplage aux flux de RETICULUM, de simulation hydraulique ou de validation physique. Pas de déploiement. Le lot est une extension, non une nouvelle implémentation des 30 lots précédents.
