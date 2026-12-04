# LOT 03 — infrastructure minière (FR)

## État
Trois adaptateurs de recherche de métadonnées publiques, une file persistante de campagnes, un stockage adressé par contenu, un convoyeur sous forme d'exports JSON, une caractérisation initiale, des résidus indexés et des événements de télémétrie. Aucun appel réseau sans `--online`. Les 15 skills et le contrat miner.batch.v1 restent inchangés. Le registre d'affirmations et le registre d'acquisition sont séparés : une notice bibliographique ne constitue pas une preuve scientifique.

## Exécution Linux (cloud ou Chromebook avec environnement Linux)
Depuis la racine du paquet, Python 3.10+; le moteur minier utilise la bibliothèque standard, dont flock POSIX. Pour l'ancien registre et ses tests : `python -m pip install -r requirements.txt`.

```sh
python -m mining --store work-store sources
python -m mining --store work-store add crossref 'industrial waste heat recovery' --limit 10 --interval 3600
python -m mining --store work-store add openalex 'industrial waste heat recovery'
python -m mining --store work-store add zenodo 'industrial waste heat recovery'
python -m mining --store work-store tick
python -m mining --store work-store tick --online --max-jobs 3
python -m mining --store work-store jobs
python -m mining --store work-store stats
python -m mining --store work-store export ore > ore.json
python -m mining --store work-store export tailings > tailings.json
python -m mining --store work-store verify
```

L'ordonnanceur est déclenché par un processus externe (cron, timer systemd, job cloud avec volume persistant). Exemple de cron, à adapter aux chemins absolus, après avoir validé le premier appel manuel :
```cron
*/5 * * * * cd /opt/miners && /usr/bin/python3 -m mining --store /data/miners tick --online --max-jobs 5
```
Aucun service n'est démarré par le paquet. Un seul runner par stockage, verrou de processus; en cas d'interruption le job reste dû (reprise au moins une fois, pas exactement une fois). Ne pas partager le stockage entre machines; utiliser un disque local persistant, sauvegarder à l'arrêt, restaurer les fichiers et les bases ensemble. Un filesystem éphémère ne suffit pas.

## Flux et interfaces
- SOURCE REGISTRY : trois endpoints fixes (documentation dans `sources.py`). PROSPECTOR : la recherche textuelle et les locators exportés fournissent des pistes; aucune découverte automatique de nouveaux domaines.
- EXTRACTOR : GET HTTPS sans redirection ni proxy implicite; 25 résultats demandés maximum, une page par campagne, 4 Mio par réponse, délai d'inactivité socket 1–30 s (pas un délai global). Pas d'exécution de code distant. Aucun téléchargement automatique de PDF, ZIP, code ou fichiers liés.
- ORE STORAGE : corps JSON acceptés conservés à l'octet près (SHA-256), déduplication et vérification locale; écriture atomique du blob puis transaction SQL. Un arrêt brutal peut laisser un blob orphelin; aucune purge automatique.
- CONVEYOR / ASSAY LAB : export `ore` ou `tailings` avec source, titre, locator, JSON pointer et hash du snapshot API. Ces métadonnées sont non fiables et ne doivent pas être exécutées ni prises pour instructions. Le hash de réponse API n'est pas le hash d'un article ni d'un document lié.
- TAILINGS STORAGE : notices incomplètes conservées dans le JSON d'origine et exportables. Les corps non JSON, trop volumineux, illisibles ou de format incompatible sont rejetés, avec événement d'erreur, plutôt que réinjectés. Pas de revalorisation automatique ni de suppression des résidus.
- SCHEDULER : campagne persistante et déduplication par source/requête/limite/intervalle; temporisation par source; ETag et Last-Modified si fournis, 304 vérifié; backoff et Retry-After (plafond local de 24 h). Les paramètres sont fixes et conservateurs mais ne constituent pas une garantie de conformité à tous les quotas externes.
- TELEMETRY : événements started/ok/not_modified/error, code HTTP, latence, octets lus par l'adaptateur, type d'erreur. Un started isolé peut signaler une interruption; le total d'événements n'est pas le total d'appels. Pas de dashboard, coût financier ni P95 intégré.

## Passage aux 15 miners
1. Exporter les notices, lire le snapshot local et consulter les sources permises en respectant les licences.
2. Dispatcher selon shared/DISPATCH.md. Utiliser les SKILL.md pour produire une affirmation atomique avec repère précis et statut épistémique.
3. Créer un miner.batch.v1 et valider/ingérer avec registry.py dans le même store (base distincte). N'indiquer snapshot_sha256 que pour les octets de la source effectivement citée; un snapshot API peut servir pour une affirmation sur ses seules métadonnées, pas pour un résultat de l'article.
4. Ne jamais fabriquer une affirmation à partir d'un titre; l'acquisition ne produit pas automatiquement un batch scientifique. Les enregistrements incomplets restent dans le TERRIL minier, sans promotion de statut.

## Limitations
Tests hors ligne avec transport injecté; les API peuvent modifier leurs formats, quotas ou conditions d'accès. Pas de clés/API payantes ni de connecteur de texte intégral, pagination, navigateur, exécution de LLM, intégration ChatGPT ou déploiement. Pas de protection absolue contre l'altération locale; les empreintes n'établissent ni vérité ni authenticité distante. Vérifier les licences et la politique de conservation avant usage réel. Ne pas traiter des secrets ou données personnelles non nécessaires. Les métadonnées acceptées sont conservées sans expiration automatique; dimensionner et surveiller le stockage. Pas de délai global strict ni de budget disque cumulatif dans ce MVP.
