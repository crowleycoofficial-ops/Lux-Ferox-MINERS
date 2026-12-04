# DIGITAL WORKSHOPS — lot 13, v2.2

Premier atelier numérique exécutable pour panneaux d'isolation civils. Entrées issues du lot 12, contrôlées par rejeu complet du stock et de la forge. Le modèle reste synthétique, non certifié, T0. Aucun ordre de fabrication ou action externe n'est émis.

## Reproduction
Depuis la racine du paquet, Python 3.10+ avec dépendances des lots antérieurs :

```sh
python -m digital_workshops.demo --output demo-workshops
python -m unittest discover -s tests -p test_workshops.py -v
python -m digital_workshops --db stock.db --snapshot ID --request examples/lot12/request.json --forge forge-output/HASH.json --outbox forge-outbox.db --output workshop-output --ledger receipts.db --cells 8
```

Remplacer ID et HASH par les identifiants retournés par les lots 11 et 12. Le démonstrateur reconstruit un stock synthétique indépendant et la file de la forge. Sans `--output`, il utilise un répertoire temporaire. Chaque rapport JSON et fichier SCAD est adressé par SHA-256. La file d'entrée est ouverte en lecture seule. Toutes les lignes attendues du snapshot sont comparées octet pour octet ; les autres demandes ne sont pas consommées. Le registre de reçus SQLite est distinct, sans suppression des dossiers d'origine. Les reçus identifient le message et le rapport, donc un même rejeu avec les mêmes paramètres n'ajoute rien ; un maillage différent produit un rapport différent. Rapports et reçus ne sont pas atomiques entre fichiers et SQLite : rejouer en cas d'interruption. Un reçu MODEL_PROCESSED signifie traité, pas validé scientifiquement. Une altération des sources ou fichiers attendus bloque le rejeu.

## Ateliers
- MECHANICA : modèle carré par défaut (côté sqrt(surface)), deux volumes contigus, épaisseur et fractions issues du dossier et du stock. Les valeurs d'export sont arrondies en décimales à 32 chiffres significatifs. SCAD paramétrique en mm. Les phases sont des couches selon z en série, ou juxtaposées selon x en parallèle. Pas d'analyse mécanique.
- MATERIA : récupération des propriétés déclarées des deux phases et de la référence biomimétique. Aucun transfert biologique ni matériau n'est validé.
- PHYSICA : solveur stationnaire 1D, volumes finis centrés, coefficients de faces par résistances de demi-cellules, solveur tridiagonal rationnel exact. Série : deux régions successives ; parallèle : deux colonnes indépendantes pondérées par la fraction de surface. Températures relatives 1 K et 0 K. Pas de rayonnement, convection, résistance de contact, ponts, effets latéraux ni transitoires. Les bornes proviennent de propriétés déclarées positives. Les calculs utilisent 8 cellules par phase par défaut, puis 16 pour comparaison (1–32 au CLI, raffinement jusqu'à 64).
- METROLOGIA : comparaison du flux, de la masse, du raffinement et des bilans de flux, avec conservation du plan d'essais du lot 12. La concordance des deux méthodes vérifie la cohérence du modèle idéal, pas sa fidélité au réel.
- FABRICA : bilan des volumes et masses des phases. Coût, énergie, déchets et fabricabilité restent inconnus.
- LOGICA : rejeu déterministe et contrôle des entrées, calcul exact et intégrité des sorties.
- ELECTRA, AUTOMATA, BIOSYNTHESIS, MORPHOGENESIS : catalogue uniquement, aucun moteur ni exécution.

`workshops.v1` regroupe le rapport, les résultats `workshop.result.v1`, le catalogue, les résidus et les métriques. Les six résidus de la forge et les trois validations physiques en attente sont conservés dans le rapport. Pas de consommateur automatique du TERRIL historique. Aucun lancement de logiciel externe sur des entrées non fiables. Les exemples SCAD ont été compilés localement avec OpenSCAD 2021.01, voir CAD_PROBE.json. L'export STL fusionne l'enveloppe géométrique et ne conserve pas les identités des phases ; les SCAD restent les sources de géométrie. Pour les reproduire : `openscad -o panel.stl examples/lot13/panel_1.scad`. Aucun STL n'est un plan de fabrication validé.

## Limites
Cas civil thermique uniquement, pas de solveur général, CAO avancée, maillage 3D, automatisation industrielle réelle, optimisation topologique, métamatériaux généraux ni simulation multiphysique. Aucun déploiement, accès réseau ou essai physique nouveau. Les 15 skills historiques restent inchangés. Le manifeste contrôle l'intégrité, pas l'authenticité.
