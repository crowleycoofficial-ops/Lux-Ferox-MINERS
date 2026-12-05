# Lot 05 — Industrial Mining / v1.4

Extension cumulative, sans migration destructive. `industrial_mining` est un registre d'acquisition distinct ; les quinze skills, les contrats et les anciens moteurs sont inchangés. Le logiciel est un prototype local, pas une mine déployée. Les notices et les extractions sont des données non vérifiées et ne doivent pas être converties automatiquement en affirmations scientifiques. Le réseau est désactivé par défaut.

## Installation et commandes

Linux ou conteneur distant, Python 3.10+, SQLite FTS5, stockage POSIX persistant. Utiliser un environnement virtuel. Pour le module PDF, PyMuPDF est optionnel, sous AGPLv3 ou licence commerciale ; vérifier les obligations avant intégration/distribution. Les tests PDF nécessitent cette dépendance.

```sh
python -m pip install -r requirements.txt -r industrial_mining/requirements.txt
python -m unittest discover -s tests -v
python -m industrial_mining --store ./industrial-store sources
python -m industrial_mining --store ./industrial-store add crossref 'industrial waste heat recovery' --limit 5 --pages 2
python -m industrial_mining --store ./industrial-store add hal 'solar thermal' --limit 5 --pages 2
python -m industrial_mining --store ./industrial-store tick
python -m industrial_mining --store ./industrial-store tick --online --workers 4 --daily 40 --max-requests 4
python -m industrial_mining --store ./industrial-store jobs
python -m industrial_mining --store ./industrial-store attempts
python -m industrial_mining --store ./industrial-store notices
python -m industrial_mining --store ./industrial-store import local pdf ./document.pdf --locator 'local:document.pdf' --license UNKNOWN
# remplacer ID par l'identifiant affiché
python -m industrial_mining --store ./industrial-store assay ID
python -m industrial_mining --store ./industrial-store search 'thermal'
python -m industrial_mining --store ./industrial-store show ID_ASSAY
python -m industrial_mining --store ./industrial-store verify
```

Les documents déjà collectés par le lot 04 peuvent être importés avec `python -m industrial_mining --store ./industrial-store import-deep ./deep-store 1` (1 = identifiant du document dans la table documents, et non de la notice). Le pont relit le registre historique en lecture seule et vérifie le SHA-256. Pour acquérir les PDF arXiv ou XML Europe PMC, utiliser le moteur lot 04 ; il n'y a pas de téléchargement intégral automatique dans le moteur lot 05. Ne pas faire tourner les anciens moteurs en parallèle sur les mêmes hôtes sans coordination externe des quotas.

## Gisements : 16 familles, 13 routes réseau, 3 imports

Dix adaptateurs hérités : Crossref, OpenAlex, Zenodo, arXiv, HAL, Europe PMC, GitHub, Internet Archive, Software Heritage, NASA NTRS. Les deux derniers restent expérimentaux. Six nouvelles voies :

| Gisement | Voie | Limite |
|---|---|---|
| EPO OPS | REST XML avec jeton OAuth Bearer externe | `EPO_OPS_TOKEN` requis ; obtention/renouvellement hors paquet ; non validé live |
| WIPO | Import local autorisé PDF/XML/CSV/texte | pas de robot PATENTSCOPE ; services PCT contractuels séparés |
| Hackster | Import local autorisé | pas d'API publique adaptée vérifiée |
| Instructables | Import local autorisé | pas d'API publique adaptée vérifiée |
| NVIDIA Research | Crossref `query.affiliation=NVIDIA` | candidats bibliographiques, ni accès direct ni couverture exhaustive |
| SIGGRAPH | Crossref `query.container-title=SIGGRAPH` | candidats bibliographiques, non exhaustif, faux positifs possibles |

Le jeton EPO doit être injecté par le gestionnaire de secrets de l'hébergeur, jamais dans un fichier de campagne. Exemple de requête CQL civile : `ta=heat`. Ne pas considérer les résultats comme une preuve de performance technique ou de liberté d'exploitation d'un brevet. Les droits d'accès, les limites et les formats API restent à vérifier en production. Les références bibliographiques sont non exécutables ; aucun lien extrait n'est automatiquement suivi.

## Parallélisation et quotas

Un seul écrivain SQLite et un verrou flock par magasin ; threads réseau uniquement. 1 à 8 workers, 1 page par hôte et par tick, 1 à 32 demandes configurables (plafond effectif de 8), 1 à 1000 tentatives par hôte sur une fenêtre glissante de 24 h, 40 par défaut. Les proxys NVIDIA/SIGGRAPH partagent le quota Crossref. Les tentatives sont réservées avant envoi et comptabilisées même après un crash. La page n'avance qu'après transaction réussie. Réponse 429/503 : respect de Retry-After (secondes ou date) avec plancher 60 s. Les limites de ce moteur ne remplacent pas les quotas officiels, qui peuvent être plus stricts (notamment octets, comptes, IP et fenêtres spécifiques). Pas de quota global partagé entre magasins ou anciens moteurs. Les réservations abandonnées restent visibles, le job est réessayable après cooldown ; pas de garantie exactement-une-fois réseau. Une invocation tick n'est pas un service permanent ; utiliser un ordonnanceur externe. Pas de redirections, pas de suivi de liens, HTTPS sur hôtes prédéfinis. Limite de 4 Mio par réponse de recherche ; dépassement rejeté, corps non conservé. Timeout socket 1 à 30 s, pas de deadline globale stricte.

## ASSAY LAB / TERRIL

Import de fichier local (24 Mio max), provenance et licence déclarée, conservation des octets par SHA-256. Analyse isolée dans un sous-processus POSIX avec CPU 20 s, mémoire virtuelle 1 Gio, sortie 32 Mio, délai 30 s ; ce n'est pas un bac à sable de sécurité. Exécuter sur un conteneur non privilégié, sans réseau ni secrets, pour documents non fiables. Formats :

- PDF : texte paginé, tableaux heuristiques (`find_tables`), métadonnées et positions des images intégrées, lignes à symboles mathématiques (candidats, pas de reconstruction LaTeX). Pas d'OCR, compréhension d'image ni analyse sémantique des figures ; graphiques vectoriels non reconnus systématiquement. Plafond 100 pages, 100000 caractères par page, 2 millions de caractères pour l'index. Le texte global et les pages peuvent être tronqués.
- XML : texte, tableaux balisés, représentations XML des équations, légendes/références de figures et suppléments, sans téléchargement. Pas de DTD ni d'entités externes. Les limites de champs sont conservatrices (certaines valeurs tronquées) : le document brut reste la référence.
- CSV : tables et texte, maximum 1000 lignes/200 colonnes, 10000 caractères par cellule. Pas d'exécution de formules ni d'analyse statistique.
- Texte UTF-8 : indexation bornée, sans extraction sémantique.

Chaque résultat est un `assay.v1` (JSON adressé par SHA-256), relié à son document et à la licence d'origine. Routes `ore` (extrait non vérifié), `mixed` (partiel avec matière récupérable) ou `tailings` (échec ou absence de texte). Les originaux et tentatives sont préservés ; la répétition d'un résultat identique est idempotente. Des réponses API erronées ayant été reçues dans la limite sont conservées avec l'événement, les erreurs avant réception n'ont pas de blob. Les données de la réserve ne constituent pas une preuve. `verify` contrôle les blobs et les clés étrangères, non l'authenticité. Le schéma `miner.batch.v1` n'est pas modifié ; le passage des résultats d'assay aux affirmations atomiques est encore manuel.

## Références et validation

- EPO OPS : https://www.epo.org/en/searching-for-patents/data/web-services/ops ; https://www.epo.org/en/service-support/ordering/fair-use
- WIPO conditions : https://www.wipo.int/en/web/patentscope/data/terms_patentscope ; https://www.wipo.int/en/web/patentscope/data/index
- Crossref : https://github.com/CrossRef/rest-api-doc ; https://www.crossref.org/documentation/retrieve-metadata/rest-api/
- NVIDIA : https://research.nvidia.com/publications ; SIGGRAPH : https://www.siggraph.org/preparing-your-content/citing-siggraph-publications/
- PyMuPDF : https://pymupdf.io/licensing

Tests locaux sur fixtures et PDF synthétique ; aucun collecteur certifié en réseau. Voir rapport et DNS_PROBE.json. Aucune installation de skill, aucun déploiement, aucun scraping de sites non raccordés.
