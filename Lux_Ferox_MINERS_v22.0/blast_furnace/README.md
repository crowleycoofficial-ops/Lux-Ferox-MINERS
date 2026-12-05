# BLAST FURNACE — lot 08 / v1.7

Première fusion structurée, déterministe et hors ligne. Entrée : instantané `concentrate.v1` issu du lot 07. Sortie : `furnace.v1`, adressée par SHA-256. Les groupes exacts admissibles deviennent des briques candidates `primitive.v1`, jamais des technologies validées. Les preuves, leurs statuts, les contraintes, les mesures et les vérifications restent attachés aux sources. Deux locators distincts ne démontrent pas l'indépendance des études.

## Exécution

Depuis la racine du paquet, Python 3.10+ avec les dépendances des lots précédents :

```sh
python -m pip install -r requirements.txt -r industrial_mining/requirements.txt
python registry.py ingest examples/lot08/demo.batch.json --store ./demo-registry
python -m blast_furnace pipeline --registry-store ./demo-registry --concentrates ./concentrates --output ./fusion --declarations examples/lot08/declarations.json --outbox ./recovery/furnace.sqlite3
python -m blast_furnace verify ./fusion/HASH.json ./concentrates/HASH.json --declarations examples/lot08/declarations.json
python -m unittest discover -s tests -v
sha256sum -c SHA256SUMS.txt
```

Remplacer chaque HASH par l'empreinte respective affichée ou figurant dans le nom des fichiers. Les exemples sont entièrement synthétiques. Pour traiter un instantané déjà disponible : `python -m blast_furnace run chemin.json --output ./fusion [--declarations chemin.json] [--outbox ./recovery/furnace.sqlite3]`. Sans déclarations, seules les briques, familles, rapprochements lexicaux et résidus existants sont exploités. `--mining-store` peut être ajouté à `pipeline` pour transporter les tâches en attente du lot 06.

## Déclarations `furnace.declarations.v1`

Le document possède exactement les champs `schema`, `ports`, `equations`, `dependencies`. Chaque liste contient au maximum 500 déclarations. Les identifiants `record_id` sont les SHA-256 des enregistrements JSON canoniques dans le registre. `pointer` indique l'emplacement dans la source; il est déclaré, non vérifié automatiquement. Une déclaration ne vaut pas une preuve. Les chaînes de quantité, domaine et conditions doivent désigner le même concept sans ambiguïté; leur comparaison est textuelle après normalisation des espaces et Unicode NFC, pas une ontologie.

- Ports : `record_id`, `direction` (`input`/`output`), `quantity`, `domain`, `conditions`, `unit`, `minimum`, `maximum`, `pointer`. Bornes décimales sous forme de chaînes. Seules les unités normalisables par le lot 07 sont acceptées. L'intersection de plages, pour des quantités et contextes identiques, est un indice à vérifier, pas une compatibilité système ni une preuve de sûreté.
- Équations : `record_id`, `scope`, `coefficients` (nom de variable canonique vers chaîne rationnelle), `constant` (chaîne rationnelle), `pointer`. Convention : somme des coefficients multipliés par les variables **adimensionnelles** + constante = 0. Le déclarant doit fournir la même normalisation, les mêmes définitions des variables et le même domaine dans `scope`. La proportionnalité exacte des coefficients et de la constante, calculée avec des rationnels, détecte des équations affines identiques à un facteur non nul près. Ni solveur symbolique général, ni interprétation automatique d'équations physiques.
- Dépendances : `record_id`, `requires_record_id`, `relation`, `pointer`. Graphe orienté déclaratif, cycles signalés pour examen, pas nécessairement erronés (ex. boucle de régulation).

Les déclarations sans référence connue, en double ou visant la quarantaine bloquent l'opération. Les déclarations référencées mais inexploitables sont conservées comme résidus. Les familles communes servent d'index, pas d'inférence de causalité. Aucun résultat n'est promu en preuve nouvelle.

## Flux circulaire et intégrité

`--outbox` écrit une file SQLite idempotente `furnace_outbox` (id = hash du payload canonique). Les résidus du concentrateur, les divergences et les nouvelles incompatibilités sont conservés avec leur contexte et leurs identifiants. Les tâches documentaires en attente sont exportées séparément. La quarantaine n'est pas réinjectée. Le producteur peut être relancé après une interruption : instantané atomique, puis transaction d'outbox. Le consommateur automatique du TERRIL lot 06 n'est pas encore raccordé à cette nouvelle file; elle n'est pas sa table `auto_recovery`.

Le contrôle d'entrée vérifie le nom, les octets canoniques, les identifiants des fiches et tâches et recalcule la concentration. Il ne prouve pas l'authenticité des sources ou des liens à partir du seul instantané : utiliser `pipeline` pour relire les registres et leurs contrôles de provenance. Le manifeste SHA-256 assure l'intégrité, pas une signature. Aucune exécution de code extrait, aucune invocation de LLM, aucune acquisition réseau ajoutée. Limites : 1 000 fiches/tâches du concentrateur, 64 Mio par entrée/sortie, 500 déclarations par catégorie, 5 000 arêtes (échec explicite si dépassement). Pas de partitionnement global, de validation industrielle, de déploiement ou de rapprochement sémantique général.
