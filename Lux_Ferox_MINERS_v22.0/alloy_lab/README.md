# ALLOY LAB — Lot 10 / v1.9

Premier moteur déterministe de recombinaison de `refinery.v1` en `alloy.v1`. Les interfaces rapprochées par le lot 08 deviennent des hypothèses de composition, avec leurs ports, identifiants de profils et vérifications à effectuer. Aucun rapprochement n'est une preuve de compatibilité physique. Le moteur conserve la provenance indirecte par le hash de l'instantané d'entrée et les identifiants des fiches ; la CLI rejoue les lots 08 et 09 avant toute production.

## Banc de conception civile

Le seul modèle quantitatif implémenté dans cette édition est un stratifié thermique idéal biphasé pour l'isolation des bâtiments. Pour une fraction volumique f de phase 1, k parallèle = f k1 + (1-f) k2 ; k série = 1/(f/k1+(1-f)/k2). La masse volumique est la moyenne volumique. Les intervalles positifs déclarés sont propagés exactement par monotonie aux deux extrêmes, avec des fractions rationnelles. Les hypothèses sont : conduction scalaire stationnaire, phases homogènes, contact parfait, absence de convection, rayonnement et vides. Les bornes ne sont ni probabilités ni intervalles de confiance. Les propriétés utilisées dans l'exemple sont fictives, pas des données mesurées ou validées par les fiches liées.

Exploration bornée des fractions et orientations ; rejet si la borne supérieure dépasse une contrainte ; front de Pareto minimisant les bornes supérieures de conductivité et de masse volumique parmi les candidats admissibles. Ce choix d'objectif est spécifique à l'étude. Aucun algorithme évolutionnaire, solveur EF, géométrie CAO, modèle de métamatériau général ni simulation multiphysique. Le lien avec le biomimétisme est une référence de profil avec ses lacunes et un plan de vérification, pas une transposition démontrée. Les modèles des autres familles demeurent à implémenter.

## Reproduction

Depuis la racine (Python 3.10+ avec dépendances des lots précédents, dont PyMuPDF et Tesseract pour les tests documentaires selon les guides antérieurs) :

```sh
python -m alloy_lab.demo
python -m unittest discover -s tests -v
sha256sum -c SHA256SUMS.txt
```

Pour un instantané produit par l'affinerie :

```sh
python -m alloy_lab run REFINERY_JSON FURNACE_JSON CONCENTRATE_JSON --furnace-declarations examples/lot08/declarations.json --refinery-declarations examples/lot09/declarations.json --declarations examples/lot10/declarations.json --output work/alloys --outbox work/outbox.db
python -m alloy_lab verify REFINERY_JSON FURNACE_JSON CONCENTRATE_JSON ALLOY_JSON --furnace-declarations examples/lot08/declarations.json --refinery-declarations examples/lot09/declarations.json --declarations examples/lot10/declarations.json
```

Utiliser les déclarations originales correspondant aux instantanés ; omettre un argument si les déclarations du lot concerné sont vides. Sans déclarations ALLOY, seules les hypothèses de composition issues des interfaces sont produites. Limites : 32 études, 256 variantes au total, 64 Mio par instantané ; aucune partition automatique. Les variantes rejetées, lacunes biomimétiques et résidus hérités sont conservés dans `alloy_outbox`, une file SQLite idempotente distincte de la quarantaine ; pas encore de consommateur automatique. Les candidats restent T0. Le SHA-256 est un contrôle d'intégrité et non une signature. La validation live, l'invocation des skills et le déploiement restent ouverts.
