# Répartition des responsabilités — quinze miners

Le miner principal est choisi par la question, non par le site hébergeur. Un DOI peut alimenter plusieurs miners, mais chaque enregistrement reste une affirmation atomique avec provenance. Les mineurs secondaires complètent des champs de connaissance distincts sans redéposer artificiellement la même affirmation. La déduplication du registre est exacte, pas sémantique.

| Question dominante | Miner principal | Relais possibles |
|---|---|---|
| Dispositif, démonstrateur | TECH | SCIENCE, PROCESS, CODE |
| Résultat scientifique | SCIENCE | MATH, DATA, FRONTIER |
| Implémentation logicielle | CODE | MATH, ROBOTICS |
| Invention brevetée | PATENT | TECH, PROCESS |
| Archive technique | LEGACY | TECH, FAILURE |
| Échec ou réfutation | FAILURE | spécialiste du domaine |
| Théorème, méthode numérique | MATH | SCIENCE, CODE |
| Propriété d’un matériau | MATERIAL | PROCESS, RESOURCE |
| Bilan énergétique | ENERGY | MATERIAL, PROCESS |
| Fonction biologique bénigne | BIO | MATERIAL, SCIENCE |
| Transformation industrielle civile | PROCESS | MATERIAL, ROBOTICS |
| Automatisation robotique civile | ROBOTICS | CODE, PROCESS |
| Signal scientifique émergent | FRONTIER | SCIENCE, FAILURE |
| Disponibilité, coût, capacité | RESOURCE | MATERIAL, ENERGY |
| Corpus ou données expérimentales | DATA | SCIENCE, CODE |

Le flux `candidate` alimente le futur concentrateur; `residue` alimente la récupération et TERRIL; `quarantine` reste séparé et ne contient que des métadonnées minimales. Un résultat négatif utilisable peut être candidat si sa portée et son usage sont établis. Les preuves contradictoires restent distinctes. Les limites de conservation, licences et sécurité s’appliquent à chaque flux. Aucun de ces relais n'est automatisé dans ce lot.
