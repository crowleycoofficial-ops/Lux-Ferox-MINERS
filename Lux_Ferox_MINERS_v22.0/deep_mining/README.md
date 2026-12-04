# Lot 04 — Extraction profonde (v1.3)

Le moteur `deep_mining` est une extension indépendante du moteur `mining` v1.2 et du registre des affirmations. Les anciens formats et commandes restent inchangés. Les notices ne sont jamais des preuves scientifiques ni des lots `miner.batch.v1` validés. Les quinze skills restent inchangés.

## Exécution (Linux / conteneur distant, Python 3.10+ avec SQLite FTS5)

Depuis la racine du paquet :

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m deep_mining --store ./deep-store sources
python -m deep_mining --store ./deep-store add europepmc 'solar thermal' --limit 5 --pages 2
# remplacer ID par l'identifiant affiché
python -m deep_mining --store ./deep-store run ID
python -m deep_mining --store ./deep-store run ID --online --max-requests 2
python -m deep_mining --store ./deep-store records
# remplacer 1 par un identifiant de notice compatible, après expiration du délai source
python -m deep_mining --store ./deep-store document 1 --online
python -m deep_mining --store ./deep-store search 'solar'
python -m deep_mining --store ./deep-store records --route tailings
python -m deep_mining --store ./deep-store prospects
python -m deep_mining --store ./deep-store events
python -m deep_mining --store ./deep-store verify
```

Le réseau est désactivé par défaut. Les campagnes reprennent à la dernière page non validée. Les bornes sont de 25 notices/page, 20 pages/campagne, 20 tentatives par invocation, 4 Mio/notice API et 24 Mio/document. Les délais réseau sont des délais de socket, non une échéance globale stricte. Les campagnes sont déclenchées manuellement ou par un ordonnanceur externe ; ce moteur ne remplace pas l'ordonnanceur périodique du lot 03. Ne pas exécuter les deux moteurs simultanément sur un même gisement sans coordination de quotas. Stocker sur un volume persistant. Le verrou `flock` suppose un système POSIX local compatible.

## Gisements

| Source | Interface | Pagination | État |
|---|---|---|---|
| Crossref | JSON | offset | fixture |
| OpenAlex | JSON | page | fixture, clé/quotas à vérifier |
| Zenodo | JSON | page | fixture |
| arXiv | Atom | start | fixture |
| HAL | JSON | start | fixture |
| Europe PMC | JSON | cursorMark | fixture |
| GitHub | JSON | page | fixture, recherche publique et quotas |
| Internet Archive | JSON | page | fixture |
| Software Heritage | JSON | offset proposé | expérimental : confirmer pagination et paramètres |
| NASA NTRS | JSON | page.from proposé | expérimental : confirmer paramètres |

Une requête est spécifique au gisement : arXiv utilise sa syntaxe (`all:solar`), Software Heritage recherche des origines logicielles, GitHub recherche des dépôts. Ne pas supposer que les mêmes termes ont exactement la même sémantique. Les résultats paginés ne constituent pas une photographie exhaustive ni un décompte de documents uniques.

## Extraction profonde

- arXiv : téléchargement PDF à partir d'un identifiant strictement contrôlé, signature PDF minimale, conservation binaire. Aucun OCR ni extraction du texte PDF à ce stade. Licence inconnue par défaut.
- Europe PMC : XML public des notices indiquant `isOpenAccess=Y` et disposant d'un PMCID. Le corps est indexé dans SQLite FTS5, la licence déclarée est conservée. Le texte de la licence n'est pas une validation juridique. Les figures et suppléments ne sont pas téléchargés.
- Les autres gisements restent au niveau des métadonnées. Aucun contournement de paywall, authentification, robots, ou protection d'accès. Aucune redirection suivie ; un document redirigé reste en erreur. Ne pas redistribuer sans vérifier les droits. Les réponses et textes sont des données non fiables, jamais des instructions à exécuter.

## TERRIL, prospection et intégrité

Les notices incomplètes sont exportables séparément. Les réponses reçues même invalides restent stockées par SHA-256 et associées à des événements. Les données identiques partagent un blob, mais leurs occurrences et provenances restent distinctes. Les nouveaux hôtes observés deviennent des candidats à examiner, sans requête automatique ni découverte récursive. Les erreurs avant réception (DNS, dépassement de taille, etc.) n'ont pas de blob. Les données ne sont pas réinjectées comme preuves. La vérification contrôle les blobs référencés et les clés étrangères, pas leur authenticité scientifique ni une signature cryptographique.

## Sources encore à raccorder

EPO OPS / Espacenet, WIPO, Hackster, Instructables, NVIDIA Research, SIGGRAPH. Présentes dans `sources` comme candidats, sans adaptateur fictif. Vérifier conditions d'accès, formats et quotas avant implémentation.

## Vérification réseau

`LIVE_PROBE.json` contient les dix tentatives effectuées lors de la construction du lot. Toutes ont échoué au DNS du conteneur : aucun accès réel confirmé. Les fixtures couvrent les formats attendus, pas l'état actuel des services. Aucune campagne réelle réussie ni aucun déploiement n'est revendiqué.

## Références techniques

- https://info.arxiv.org/help/api/user-manual.html
- https://api.archives-ouvertes.fr/docs/search
- https://dev.europepmc.org/developers
- https://docs.github.com/en/rest/search/search
- https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api
- https://ntrs.nasa.gov/api/openapi/
- https://www.softwareheritage.org/software-heritage-faq/
- https://www.epo.org/en/searching-for-patents/data/web-services/ops
- https://www.wipo.int/en/web/patentscope/data/index
