# ECOGENESIS — lot 19 (v2.8)

Premier modèle discret de métabolisme industriel civil : flux fictifs de papier, comparaison linéaire/circulaire, stocks, récupération et résidus. Les coefficients sont synthétiques, non une recette industrielle. Le modèle ne simule ni chimie ni thermodynamique réelle. Les coûts sont des unités nominales, pas des joules. Les ticks sont logiques, pas des secondes.

## Reproduction
Depuis la racine du paquet, avec les dépendances des lots antérieurs installées :

```sh
python -m ecogenesis compare examples/lot19/request.json
python -m ecogenesis demo work/eco19
python -m ecogenesis verify work/eco19/eco.sqlite3
python -m unittest discover -s tests -p test_ecogenesis.py -v
```

Le répertoire du démonstrateur doit être neuf. `EcoWorld` hérite de `ResearchWorld`, sans modification des modules historiques. `run_eco(branch, expected, parameters)` retourne un reçu, un hash de rapport et la nouvelle tête. Les paramètres sont bornés, aucun code externe n'est exécuté. `verify_eco()` rejoue les rapports et vérifie aussi la mémoire SYNAPSE héritée. Chaque rapport est un objet adressé par contenu, non un résultat de solveur NOMOS. Une expérience identique sur une branche est réutilisée sans coût de calcul supplémentaire. Une bifurcation représente une expérience contrefactuelle, non une duplication physique de matière.

## Sémantique
Les deux opérations sont bornées par les ressources au début du tick, et les sorties ne deviennent disponibles qu'au tick suivant. En cas de compétition énergétique, production prioritaire; la matière récupérée est consommée avant la matière vierge. Ces choix déterministes ne prétendent pas optimiser l'ensemble du réseau. Les cinq stocks matériels restent non négatifs et leur somme est constante. Les coûts nominaux débités sont transférés vers un compteur de consommation; cela n'est pas une loi physique de conservation énergétique. Les stocks de chutes, résidus et matière récupérée restante sont référencés dans TERRIL sans les compter deux fois. La matière récupérée restante reste disponible; le résidu terminal n'a pas de filière de récupération modélisée.

Banc : 1000 g initiaux, 100 unités nominales, 12 ticks, capacité de production 2 et récupération 3 lots/tick. Filière linéaire : 800 g de produit et 200 g de chutes, coût 40. Filière circulaire : 880 g de produit, 55 g de résidu, 45 g récupérés non utilisés et 20 g vierges, coût 66. 120 g récupérés effectivement réutilisés. Deux branches, trois états, deux rapports, aucun coût au rejeu. Aucun résultat physique validé.

## Limites
Réseau spécialisé à deux opérations, sans optimisation de calendrier, énergie physique, coûts économiques, autocatalyse, populations biologiques, niches, agents, échange automatique avec STOCKPILE ni consommateur du TERRIL historique. Aucun transfert vers une machine réelle, déploiement ou réseau externe. Les rapports restent des hypothèses calculées sur données fictives. Les futurs développements doivent distinguer la comptabilité de ressources des modèles constitutifs et de leur validation.
