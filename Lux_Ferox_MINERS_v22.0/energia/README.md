# ENERGIA — lot 24, v3.3

Banc hors ligne de récupération de chaleur basse température pour un bâtiment civil idéalisé. Aucun raccordement à un équipement, aucun dimensionnement industriel. Trois politiques : `baseline` (chauffage électrique résistif idéal), `direct` (récupération simultanée), `storage` (récupération et stockage thermique idéal à température fixe).

## Reproduction
Depuis la racine du paquet, avec les dépendances des lots précédents installées :

```sh
python -m energia compare examples/lot24/request.json
python -m energia demo work/energia24
python -m energia verify work/energia24/energia.sqlite3
python -m unittest discover -s tests -p test_energia.py -v
```

Le dossier du démonstrateur doit être neuf. `run` accepte également le fichier de demande. `EnergiaWorld` étend `CyberWorld` et conserve les états et rapports dans SQLite. Le coût logique est le nombre d'intervalles, distinct de l'énergie physique. Le rejeu vérifie le rapport et ne débite pas de nouveau coût logique. L'historique TERRIL conserve les besoins non satisfaits, rejets et pertes.

## Modèle
Les profils sont des énergies entières en J par intervalle (et non des puissances). Les températures sont en K. Récupération directe seulement si la source est strictement plus chaude que la demande. Le stockage est un réservoir idéal isotherme à la température de demande. Les pertes sont une fraction entière par intervalle, arrondie vers le bas ; changer le pas sans recalibrer ce coefficient change le modèle. La chaleur disponible est affectée en priorité à la demande simultanée, puis au stockage ; le stockage couvre la demande restante avant le chauffage électrique. Pas de pompe à chaleur, de débit, de cinétique, de coût d'équipement ni d'optimisation générale.

À chaque pas : source + électricité + stock initial = chaleur livrée + rejet + pertes + stock final. Besoin = chaleur livrée + besoin non satisfait. L'exergie d'une chaleur Q échangée à température de réservoir constante T est Q(1-T0/T). L'électricité est assimilée à du travail pur. Les flux rejetés et les pertes sont supposés finalement équilibrés avec l'environnement T0 ; l'exergie détruite calculée est celle du système élargi avec ces dissipations. Elle ne représente pas l'exergie encore récupérable à un point intermédiaire. Les rapports conservent les fractions rationnelles exactes et une approximation flottante en J. Il n'y a pas de validation physique indépendante.

## Banc synthétique
8 intervalles d'une heure ; référence 293 K, source 333 K, demande 313 K ; 7 kWh de chaleur disponible, 6,5 kWh demandés, stockage de 2 kWh et perte de 2 % par intervalle. Électricité idéale : 6,5 / 4 / 2,097615833 kWh (baseline/direct/storage). Demande satisfaite dans les trois cas. Les bilans entiers sont exacts. Cela ne prédit pas des économies sur un bâtiment réel.

## Limites et suites
Les profils ne dérivent pas encore du simulateur CYBERNETICA : raccordement de persistance uniquement. Les unités conventionnelles ECOGENESIS/BIOSPHERA ne sont pas converties en joules faute de données physiques. Pas de réseau multiport, de stockage électrique, de convertisseur général ni de déploiement. La réutilisation thermique réelle nécessite un modèle d'échange et des mesures. Les rejets restent des données de recherche, non une ressource automatiquement utilisable.
