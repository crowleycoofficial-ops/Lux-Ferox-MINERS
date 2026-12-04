# Lot 06 — Complexe minier autonome et TERRIL (v1.5)

Extension additive du registre SQLite du lot 05. Les quinze skills et tous les moteurs historiques restent inchangés. Le moteur orchestre des campagnes et distribue des tâches documentaires ; il n'exécute pas de LLM et ne produit pas automatiquement d'affirmations dans `miner.batch.v1`. Les données restent des candidats non vérifiés.

## Exécution

```sh
python -m pip install -r requirements.txt -r industrial_mining/requirements.txt
# Optionnel : SFTP et BigQuery
python -m pip install -r autonomous_mining/requirements-optional.txt
python -m unittest discover -s tests -v
python -m autonomous_mining --store ./industrial-store tick --config autonomous_mining/config.example.json
python -m autonomous_mining --store ./industrial-store run --config autonomous_mining/config.example.json --interval 60 --online --ocr
python -m autonomous_mining --store ./industrial-store stats
python -m autonomous_mining --store ./industrial-store recovery
python -m autonomous_mining --store ./industrial-store dispatch
python -m autonomous_mining --store ./industrial-store verify
python -m autonomous_mining --store ./industrial-store benchmark --config autonomous_mining/config.example.json --cycles 3 --interval 1
```

Linux, Python 3.10+, stockage POSIX persistant. Réseau désactivé par défaut ; `--online` active les opérations réseau configurées et le lot 05. `--ocr` requiert Tesseract avec anglais et français, ainsi que PyMuPDF (AGPL/commercial). Ne pas faire tourner des écrivains concurrents sur le même magasin. Utiliser un conteneur non privilégié sans réseau ni secrets pour traiter des documents non fiables ; le sous-processus de caractérisation n'est pas un sandbox. Le Dockerfile et Compose sont fournis, non construits ni déployés ici. Exemple de configuration hors ligne : `docker compose -f deploy/compose.yaml up --build`. Pour le cloud, volume persistant, sauvegardes SQLite et blobs cohérentes, secrets et limites de ressources sont nécessaires. Pas de service permanent lancé dans ChatGPT.

## Brevets : supprimer l'intervention manuelle récurrente

1. **WIPO PCT SFTP** : le fournisseur propose des produits hebdomadaires et historiques. Après obtention des identifiants, renseigner l'hôte, le répertoire et la clé d'hôte vérifiée. Le moteur synchronise les fichiers réguliers ZIP/XML/PDF/CSV/TXT et les ingère automatiquement. Aucun scraping de l'interface PATENTSCOPE. Le compte/flux réel et les formats spécifiques ne sont pas testés. Les produits peuvent être payants.
2. **Google Patents Public Data** : la route BigQuery recherche les publications `WO` par dates et terme dans le titre. Requête paramétrée, curseur par publication, plafond de données facturables obligatoire par requête. Nécessite un projet GCP avec autorisation et éventuelle facturation. Ce corpus est bibliographique mondial, texte intégral surtout US ; ce n'est pas le flux original WIPO ni un miroir exhaustif. La documentation publique du schéma consultée est ancienne : vérifier fraîcheur/couverture en production. Le plafond `max_bytes` est par requête, pas un budget global ; ne pas activer sans budget cloud.
3. **Répertoires d'arrivée** : les imports locaux sont automatisés pour WIPO, EPO, Hackster et Instructables. Tout fournisseur externe peut déposer atomiquement les fichiers obtenus dans ces répertoires. Le téléchargement direct des deux derniers sites n'est pas implémenté.

Exemple de configuration (remplacer les valeurs, pas de secrets dans JSON) :
```json
{
  "sftp": [{"source":"wipo","path":"/data/inbox/wipo","host":"HOST_FOURNI_PAR_WIPO","user":"COMPTE","remote":"/REPERTOIRE_FOURNI","known_hosts":"/run/secrets/known_hosts","license":"DROITS_DU_FLUX","max_files":4}],
  "google_wo": [{"project":"PROJET_GCP","term":"heat recovery","start":20200101,"end":20201231,"limit":100,"max_bytes":1000000000}]
}
```
`MINERS_SFTP_KEY` est le chemin d'une clé privée injectée par l'environnement ; authentification SSH par clé/agent. Vérification stricte des clés d'hôte. BigQuery utilise Application Default Credentials. Ne pas placer les clés dans le dépôt. La synchronisation SFTP fait confiance au couple taille/mtime pour détecter les mises à jour ; les données importées sont hachées. Seuls les fichiers stables sont acceptés. Les exports Google conservent leur provenance BigQuery, pas WIPO comme fournisseur : `source=wipo` désigne la filière WO dans le registre hérité. Une page par configuration par tick ; une requête achevée n'est pas répétée, modifier la fenêtre pour une nouvelle campagne. Pas de garantie d'exhaustivité en cas de modification du corpus pendant la pagination.

## Fonctionnement

- Dispatcher : règles heuristiques multilingues et source, jusqu'à cinq spécialisations ; files persistantes `auto_dispatch`. Les sources et pointeurs d'origine sont conservés. Les skills ne sont pas invoqués automatiquement.
- Prospecteur : domaines issus des notices et extraits, qualification minimale `KNOWN_ADAPTER_HOST` ou `CANDIDATE`. Pas de suivi arbitraire de liens ni d'ajout automatique de nouveaux connecteurs.
- Campagnes périodiques : un job par fenêtre temporelle, historique distinct, pas de rattrapage des fenêtres manquées. Quotas lot 05 (par magasin et par hôte), limités à 8 workers. SFTP/BigQuery ont des budgets séparés, non inclus dans les quotas HTTP. Pas de deadline globale ni de plafond mensuel intégré.
- ASSAY : caractérisation automatique des documents importés, limite configurable ; les notices acquises par HTTP ne sont pas automatiquement converties en documents complets. Le pont lot 04 reste disponible.
- TERRIL : archives originales adressées par SHA-256, résultats partiels et erreurs préservés, récupération UTF-16 BOM, tables/formules/figures déjà extraites, OCR de trois pages sans texte par traitement. Réinjection des candidats récupérés dans les files spécialisées, provenance de l'assay et de l'original. Les résultats restent distincts des sources, sans promotion épistémique. Aucun modèle génératif ou recombinaison scientifique autonome.
- Sous-produits : passages contenant des marqueurs de limites/résultats inattendus, offsets et références ; pas de détection sémantique fiable.
- Benchmark : cycles, latences observées, compteurs, erreurs, tailles de réserves via registre. Ne constitue pas un benchmark de performance réelle sans corpus et réseau représentatifs.

Les imports sont limités à 128 Mio par fichier, 24 Mio par membre, 2 000 membres et 256 Mio d'expansion déclarée. Pas de décompression imbriquée, pas d'extraction de chemins ZIP sur disque. Un membre non traité reste représenté dans le registre et l'archive originale. Les très gros lots, formats PCT spécifiques (DTD, ST.36/ST.96), archives chiffrées, concaténations XML et formats non pris en charge nécessiteront un adaptateur complémentaire. Les fichiers au-delà de la limite ne sont pas acquis ; ils restent chez leur source. `done` signifie traitement du lot terminé, pas extraction intégrale réussie. La reprise d'un crash est idempotente pour les imports stables ; une requête distante peut être répétée si interruption avant enregistrement du curseur. Pas de garantie de traitement exactement une fois.

## Références
- WIPO PCT data products: https://www.wipo.int/en/web/patentscope/data/index
- WIPO conditions: https://www.wipo.int/en/web/patentscope/data/terms
- Google/IFI CLAIMS public patent data: https://github.com/google/patents-public-data
- EPO bulk datasets: https://www.epo.org/en/searching-for-patents/data/bulk-data-sets

Tests SFTP et BigQuery simulés, OCR sur PDF synthétique, tests de reprise locale. Validation réseau, authentification réelle, volumes PCT industriels et déploiement restent ouverts.
