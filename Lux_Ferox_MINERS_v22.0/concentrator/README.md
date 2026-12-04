# CONCENTRATOR — Lot 07 / v1.6

Prototype local déterministe. Transforme les lots `miner.batch.v1` en un instantané `concentrate.v1`. Les files `auto_dispatch` du lot 06 sont raccordées séparément : tâches documentaires en attente, jamais des affirmations scientifiques. Aucun LLM, aucune acquisition réseau, aucune exécution du contenu collecté.

## Exécution

```sh
python -m pip install -r requirements.txt -r industrial_mining/requirements.txt
python -m unittest discover -s tests -v
# Exemple synthétique uniquement :
python registry.py ingest examples/lot07/concentrator.batch.json --store ./demo-registry
python -m concentrator run --registry-store ./demo-registry --output ./concentrates
# Exploitation réelle : après ingestion de lots produits par les miners
python -m concentrator run --registry-store ./registry-store --mining-store ./industrial-store --output ./concentrates
python -m concentrator verify ./concentrates/<sha256>.json
```

Les deux magasins d'entrée sont indépendants. L'un ou l'autre est facultatif, mais au moins un est requis. Pour les tâches seules : `python -m concentrator run --mining-store ./industrial-store --output ./concentrates`. Exécuter après un cycle du lot 06 ; pour un instantané cohérent entre deux magasins, arrêter les écrivains avant la lecture. Aucun changement dans les tables héritées. Les instantanés sont enregistrés atomiquement, adressés par SHA-256 et reproductibles sur entrées identiques. `verify` vérifie le contenu et le nom de l'instantané, non une signature ou la vérité des affirmations. Les sources sont vérifiées lors de `run` (empreintes des batches, liens, blobs et cohérence des références). Les métadonnées notices/récupérations ne sont pas recalculées depuis les originaux ; leur vérification sémantique reste ouverte.

## Sortie `concentrate.v1`

- `input` : identifiants des lots, fiches et tâches d'origine.
- `groups` : regroupement exact après NFC et normalisation des espaces, sensible à la casse, distinct par route (`candidate`, `residue`, `quarantine`). Ce n'est pas une preuve d'équivalence : tous les membres originaux, statuts, sources, licences, conditions, contraintes, vérifications et liens batch/miner sont conservés. Une source reprise par plusieurs miners n'est pas une preuve indépendante.
- `families` (dans chaque groupe) : onze familles fonctionnelles, étiquetage heuristique à partir des fonctions déclarées ; `unclassified` si aucune correspondance. Les catégories ne constituent pas une ontologie validée.
- `measurements` : valeur originale et conversion décimale explicite vers une unité de référence. Quinze dimensions (longueur, masse, temps, puissance, énergie, pression, force, fréquence, température absolue, écart de température, rapport, tension, courant, vitesse, masse volumique). L'unité est sensible à la casse ; pas de conversion d'une plage, d'une incertitude, d'une unité ambiguë ou inconnue. La température absolue doit être explicitement indiquée dans la quantité ; les écarts utilisent Δ°C/ΔK. Les nombres JSON non entiers ont déjà été lus par le parseur Python ; fournir une chaîne décimale pour une précision d'origine supérieure à celle du flottant. Aucune extraction automatique de mesures depuis le texte libre.
- `lexical_review` : suggestions de rapprochement à partir de Jaccard sur les ensembles de mots (>= 0,8 et au moins cinq mots communs), limitées à 1 000 liens. Pas de fusion sémantique automatique, de traduction ni d'inférence de synonymie. La présence d'une négation peut produire une proximité trompeuse : les deux textes restent distincts.
- `measurement_review` : valeurs différentes pour un même groupe candidat, quantité, conditions explicites, dimension et unité. Différence à examiner, pas contradiction démontrée. Aucune tolérance ni incertitude inférée ; conditions identiques en texte ne garantissent pas la comparabilité expérimentale.
- `terril` : fiches résiduelles et mesures non normalisées à réexaminer. `isolation` : quarantaine, sans réinjection. Les originaux ne sont ni effacés ni altérés. Cette file de sortie est portable, mais le lot 06 ne la consomme pas automatiquement : le raccord inverse reste à faire.
- `pending_tasks` : identifiants de dispatch, pointeurs, provenance et empreintes des données documentaires vérifiées. Les originaux restent dans le magasin industriel ; ces tâches n'ont pas encore produit de batch scientifique. Aucun statut `observed` ajouté. Les deux flux ne sont pas artificiellement reliés en l'absence d'une correspondance d'identifiants explicite.

## Teneur et rendement

`metrics` compte les fiches, groupes, statuts, mesures normalisées, résidus et tâches en attente. Un candidat est dit structurellement exploitable lorsqu'il est routé `candidate`, possède une fonction et au moins une prochaine vérification. Cela inclut les hypothèses/non-vérifiés, ce n'est pas une validation. `actionable_per_mib_batch` = nombre de candidats structurellement exploitables × 1 048 576 / octets JSON des batches ingérés (null en absence de batch). Ce dénominateur ne représente pas les octets de documents originaux ni les tokens ; le score est une mesure de densité de fiches, sensible au découpage et à la redondance. Les groupes distincts sont également comptés. Comparer uniquement à corpus et stratégie de découpage constants. Aucune mesure de rendement industriel réel.

## Bornes et étapes ouvertes

1 000 fiches, 1 000 batches, 1 000 tâches, 16 Mio de JSON du registre, 16 Mio de payloads de dispatch, 64 Mio de blobs distincts lus ; dépassement = erreur explicite, sans troncature silencieuse de l'entrée. Prototype par instantané, pas encore de partitionnement incrémental à grande échelle. Les suggestions lexicales coûtent O(n²). Le stockage d'instantanés peut croître ; politique de rétention et partitionnement à définir. Aucun accès réseau, installation de skills, lancement de service, déploiement ou coût cloud. Test de laboratoire synthétique uniquement. Étape suivante : pont de production des batches, partitionnement, raccord retour TERRIL puis BLAST FURNACE (croisement et compatibilité des briques).
