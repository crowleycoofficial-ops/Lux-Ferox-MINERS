# Contrat miner.batch.v1

Les quinze miners partagent le même schéma. Un lot correspond à une recherche; un enregistrement correspond à une affirmation atomique liée à une source. Des affirmations contradictoires restent distinctes. Les liens ne sont pas des preuves en eux-mêmes.

## Routage
- candidate : matière potentiellement exploitable par concentration; jamais synonyme de preuve ni de validation industrielle.
- residue : information contextualisée non prioritaire, négative, contradictoire ou sans application immédiate; destination TERRIL ou récupération.
- quarantine : métadonnées minimales d'une information à isoler (provenance douteuse, contamination, accès/licence incertains); ne pas conserver de charge malveillante, de secrets ni de contenu interdit.

`observed` signifie observation explicitement rapportée par la source, pas réplication indépendante. `inferred` signifie inférence; `hypothesis` proposition à vérifier; `refuted` réfutation documentée; `unverified` preuve insuffisante. Une affirmation réfutée ne peut être routée comme candidate dans ce profil initial. Les autres statuts n'impliquent aucune promotion automatique. Les résultats négatifs observés peuvent être de la matière candidate si leur usage est clairement identifié.

`pointer` désigne la section, figure, page, fichier ou autre repère précis. `license` vaut `unknown` si non établie. `accessed_at` est la date réelle de consultation. `snapshot_sha256` est facultatif : ne le renseigner que si les octets ont réellement été hachés. Le registre ne télécharge pas les sources et ne vérifie pas cette empreinte distante. Les mesures conservent leurs unités et conditions. Aucun score scientifique automatique.

Le registre conserve les lots originaux et leurs liens aux enregistrements; identifiants SHA-256 du JSON canonique local (tri des clés, UTF-8, compact, pas RFC 8785). Des lots différents peuvent référencer un même enregistrement exact. Les changements de contenu restent distincts. Aucune suppression ni promotion automatique. Le registre n'est pas un stockage WORM ni un système de signature.

## Extension lot 02
La version du contrat reste `miner.batch.v1` : seul le catalogue des identifiants est élargi. Les lots 01 restent valides; les anciens validateurs doivent être mis à jour pour les neuf nouveaux identifiants. Les enregistrements synthétiques restent dans un registre de démonstration. La revalorisation de résidus produit de nouveaux enregistrements reliés aux sources, sans modifier les précédents. Aucun accès externe ni réexécution automatique n’est fourni par ce lot.
