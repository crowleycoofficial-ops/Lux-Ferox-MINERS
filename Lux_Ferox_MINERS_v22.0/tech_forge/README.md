# TECH FORGE — lot 12 (v2.1)

Prototype déterministe de conception civile, hors ligne. Il transforme une demande d'isolation de bâtiment en concepts et dossiers de travail, à partir d'un instantané TECH STOCKPILE vérifié. Aucun concept n'est certifié ni prêt à fabriquer.

## Reproduction
Depuis la racine du paquet (Python 3.10+ avec dépendances des lots précédents) :

```sh
python -m tech_forge.demo
python -m unittest discover -s tests -p test_forge.py -v
python -m tech_forge --db stock.db --snapshot ID --request examples/lot12/request.json run --output forge-output --outbox forge-outbox.db
python -m tech_forge --db stock.db --snapshot ID --request examples/lot12/request.json verify forge-output/HASH.json
```

Remplacer ID par l'identifiant d'un instantané du stock (voir `stockpile/README.md`) et HASH par l'empreinte retournée. Le démonstrateur crée et détruit son propre stock temporaire synthétique. Le CLI utilise un stock persistant existant.

## Contrats et fonctions
`forge.request.v1` : finalité `civil_building_insulation`, conditions exactes du stock, surface m², grille d'épaisseurs m (1–32 valeurs distinctes positives), conductance surfacique maximale W/(m² K), masse maximale kg. Nombres rationnels sous forme de chaînes. Exemple fourni. Le modèle sélectionne exclusivement les alliages admissibles de l'instantané, avec propriétés de même version parente, mêmes conditions et unités. Il vérifie l'index et reconstruit les entrées depuis le contenu immuable. Il ne valide pas scientifiquement leurs valeurs.

`forge.v1` contient la demande, les concepts avec références versionnées, les identifiants Pareto, dossiers, résidus et métriques. `forge.dossier.v1` contient fonctions, architecture, nomenclature volumique des phases, références biomimétiques déclarées, ressources inconnues, hypothèses, tâches MECHANICA/MATERIA/PHYSICA/FABRICA et vérifications à effectuer. Le front de Pareto minimise simultanément les bornes supérieures de conductance et masse, et l'épaisseur. La nomenclature ne compte ni déchets ni pièces auxiliaires.

Modèle idéal : G/A = k/t, m = rho*A*t. Chaque borne est calculée en rationnels exacts, avec des dimensions positives. Les contraintes portent sur les bornes supérieures. G/A est la conductance du panneau seul, **pas** le coefficient U réglementaire de la paroi complète. Contact parfait, conduction stationnaire et unidimensionnelle, sans ponts thermiques, films superficiels, rayonnement, convection, humidité ni supports. Les propriétés des phases sont héritées du modèle synthétique et non mesurées. Aucun coût ou besoin énergétique de fabrication n'est inventé.

`forge.outbox.v1` : les dossiers et résidus sont écrits séparément dans une table SQLite append-only logique, avec empreinte et état PENDING. La répétition de la même opération n'ajoute pas de lignes. Les concepts dominés sont conservés sans être déclarés inutiles pour d'autres besoins. Les consommateurs automatiques (ateliers/TERRIL) restent à développer. Le snapshot et l'outbox ne constituent pas une transaction distribuée atomique ; rejouer en cas d'interruption.

## Limites
256 concepts au maximum par demande, sélection exhaustive bornée, pas de conception multiphysique, CAO, solveur général, LLM ou lancement des ateliers. Les ressources et transferts biologiques sont déclaratifs. Pas de validation réseau, déploiement, fabrication ni validation physique. Le manifeste contrôle l'intégrité, pas l'authenticité. Les tests et le benchmark utilisent des données fictives. Les modules hérités ne sont pas modifiés.
