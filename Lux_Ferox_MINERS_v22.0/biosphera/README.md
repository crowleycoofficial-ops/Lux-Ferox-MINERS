# BIOSPHERA — lot 20 (v2.9)

Prototype d'écologie computationnelle abstraite, sans organisme réel, sans moteur graphique et sans procédé biologique. Deux guildes de jetons matériels représentent des fonctions de production et de récupération. Les niches sont des rôles fixes, pas des espèces évolutives. Les règles ne décrivent aucune cinétique réelle.

## Modèle

Les quatre stocks `nutrient`, `producer`, `recycler`, `detritus` sont exprimés en jetons entiers, chaque unité de population comptant pour un jeton. Le budget `energy` est une convention de comptabilité, pas des joules. À chaque cycle, un renouvellement de plafond(population/10) retourne au détritus ; un choc facultatif transfère une fraction des survivants au détritus. Les activités utilisent uniquement les stocks au début du cycle, en fonction des survivants : production, croissance du recycleur, puis récupération (priorité déterministe). Chaque activité coûte une unité nominale. La récupération convertit le détritus en nutriment, sans créer de matière. Aucune croissance spontanée si une guilde est absente. La somme des quatre stocks et la somme budget restant + dépensé sont invariantes.

## Reproduction

Depuis la racine du paquet, avec les dépendances des lots précédents installées :

```sh
python -m biosphera compare examples/lot20/request.json
python -m biosphera demo work/biosphera
python -m biosphera verify work/biosphera/bio.sqlite3
python -m unittest discover -s tests -p test_biosphera.py -v
```

Utiliser un dossier neuf pour `demo`. Le rapport de benchmark contient cinq branches : contrôle et recyclage à 600 puis 1200 unités nominales, et recyclage sans perturbation à 600. Chaque paire compare uniquement l'activation du recyclage, toutes autres conditions identiques. Les unités computationnelles NIDUS (une par cycle) sont distinctes du budget simulé. Le rejeu vérifie le rapport en recalculant le modèle ; il ne débite pas de nouvelles unités logiques mais utilise du CPU réel. Les rapports et résidus sont adressés par contenu et rattachés aux états NIDUS via `BioWorld`, qui hérite de `EcoWorld`. Les résidus restent des objets à réexaminer, sans consommateur automatique du TERRIL historique.

## Limites

Population finale et somme des populations par cycle sont des observables distinctes, pas des mesures de valeur ou de fitness biologique. La récupération peut réduire la population finale si elle consomme le budget disponible. Les paramètres sont fictifs, les résultats déterministes et non généralisables à une biosphère réelle. Pas d'autocatalyse chimique, de génétique, d'optimisation des organismes, d'écologie spatiale, d'évolution des niches, de homeostasie active ni de biologie expérimentale. Le choc est un transfert comptable abstrait. Aucune validation physique. Pas de LLM, d'API externe ou de déploiement. Limite de 128 cycles par rapport. Le lot conserve les fichiers techniques historiques à l'octet près ; le manifeste SHA-256 exclut sa propre empreinte, sans signature.
