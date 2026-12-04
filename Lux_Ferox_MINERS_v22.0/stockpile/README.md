# TECH STOCKPILE — lot 11 / v2.0

Réserve technologique locale, persistante et versionnée. `stockpile.v1` stocke les instantanés complets `refinery.v1` et `alloy.v1`, après rejeu de la chaîne amont via `alloy_lab.verify`. Les identifiants de versions SHA-256 couvrent le contenu, les liens parents et le statut. Ce n'est ni une signature ni une preuve externe. Le registre est append-only par l'API, non inviolable face à un administrateur de la base.

## Bibliothèques

- `primitive`, `profile`, `material`, `topology`, `bio_pattern`, `model`, `property`, `interface`, `composition`, `alloy`, `resource`.
- Les modèles, déclarations, preuves originales, conditions, bornes et vérifications restent accessibles par les charges utiles et liens de filiation. Les coûts ou ressources numériques non déclarés ne sont jamais inventés ; `resource` indexe les contraintes textuelles.
- Les variantes non admissibles selon le modèle, la quarantaine et les résidus sont conservés dans les instantanés complets ; ils ne sont pas promus en alliages utilisables. Le TERRIL n'est pas consommé automatiquement. Les profils incomplets sont indexés avec leur statut explicite.
- Recherche par instantané, famille exacte, sous-chaîne textuelle, nature, quantité, unité, conditions et bornes rationnelles exactes. Les recherches numériques exigent quantité, unité et conditions. Une plage entière doit respecter les bornes demandées. Pas de conversion d'unités supplémentaire, ni d'inférence de compatibilité physique. La sélection conserve aussi les variantes admissibles dominées.
- Historique : l'identifiant logique est celui de l'objet amont ; une nouvelle version du même identifiant logique est conservée. Si une déclaration amont change d'identifiant, aucune identité sémantique n'est présumée. Les instantanés sont distincts et les requêtes ne mélangent pas leurs versions.

## Exécution

Depuis la racine du paquet (Python 3.10+ avec dépendances des lots précédents) :

```sh
python -m pip install -r requirements.txt
python -m stockpile.demo
python -m unittest discover -s tests -v
```

Exemple d'ingestion (remplacer les chemins par les instantanés effectivement produits) :

```sh
python -m stockpile --db work/stock.db ingest ALLOY.json REFINERY.json FURNACE.json CONCENTRATE.json --fd examples/lot08/declarations.json --rd examples/lot09/declarations.json --ad examples/lot10/declarations.json
python -m stockpile --db work/stock.db search SNAPSHOT_ID --kind alloy
python -m stockpile --db work/stock.db search SNAPSHOT_ID --kind property --quantity conductivity_W_mK --unit 'W/(m·K)' --conditions 'synthetic steady state fixture' --maximum 0.13
python -m stockpile --db work/stock.db history primitive PRIMITIVE_ID
python -m stockpile --db work/stock.db snapshot SNAPSHOT_ID
python -m stockpile --db work/stock.db verify
```

`verify` contrôle les hashes, reconstruit l'index et compare les entrées, relations d'appartenance et clés étrangères. Il ne valide pas scientifiquement les matières ; le rejeu complet des lots précédents a lieu à l'ingestion, et nécessite les fichiers amont. Utiliser `verify` avant une campagne d'exploitation. La base ne conserve pas les fichiers de déclaration amont séparément : les garder avec les instantanés pour un rejeu indépendant. Sauvegarder la base via l'API SQLite backup ou après arrêt propre des écritures (WAL).

## Limites

Prototype local : SQLite, index SQL par type et identité, filtrage en Python pour propriétés et texte ; 50 000 entrées maximum par instantané, plafond de 1 000 résultats par requête et limites amont inchangées. Pas d'index sémantique ou vectoriel, de validation réseau, de déploiement, de solveur nouveau ni de certification expérimentale. Pas de suppression ni de fusion automatique des identités logiques. Le benchmark est entièrement synthétique. Le stock est destiné à la recherche et aux études civiles ; les modèles et documents sont des données, non des commandes exécutables.
