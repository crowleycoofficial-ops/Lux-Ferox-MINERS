# Exploitation / Operations

## Français

La branche principale contient la distribution originale, ses sources consultables et la CI. Le manifeste couvre les 1 546 fichiers de la distribution hors manifeste. Pour reproduire la CI, utiliser Linux et Python 3.13, installer `python -m pip install -r requirements-ci.txt`, puis exécuter dans `Lux_Ferox_MINERS_v22.0` les commandes ci-dessous. Le workflow publie les rapports de tests et de benchmarks.

Le pilote Crossref s’exécute dans le dépôt privé Lux-Ferox-NIDUS le lundi à 06 h 17 UTC et à la demande. Chaque exécution traite au plus une requête et trois notices. La réponse brute, les liens de provenance et les résidus restent privés. Le registre SQLite est traité sur le disque du runner. Le workflow vérifie sa restauration avant de versionner une sauvegarde par campagne. Pour reprendre après interruption, relancer le workflow sur main. Le fichier checkpoint.sha256 contrôle les octets par comparaison avec la version Git attendue. Une nouvelle exécution peut répéter une requête interrompue avant sa sauvegarde. La déduplication locale porte sur l’instantané, la source et le pointeur.

NIDUS conserve séparément la simulation historique du lot 210. Décoder history/lot210/world.sqlite3.gz.b64, décompresser gzip et utiliser magnum_opus verify. Réserver les observations physiques et les validations indépendantes à leurs registres correspondants. Les moteurs Python de ce pilote fonctionnent sans modèle de langage. Les extensions nécessitant des clés, une inférence ou des équipements sont décrites dans leurs guides respectifs.

## English

Use Linux with Python 3.13. Install `python -m pip install -r requirements-ci.txt` at the repository root and run the commands below inside the distribution. CI compares the tracked sources with the ZIP, checks its manifest, and publishes test and benchmark logs.

The private NIDUS workflow runs on Mondays at 06:17 UTC or by manual dispatch. The pilot requests up to three Crossref metadata records per run. It restores the previous checkpoint, updates SQLite on runner disk, verifies a fresh extraction and commits one versioned backup. The private snapshot contains the response bytes, provenance and residues. A rerun after an interrupted request can repeat a network call. The registry keys records by snapshot, source and pointer. The historical simulation has a separate backup and full semantic replay. Scientific review and physical validation require independent evidence.

```sh
sha256sum --strict --quiet -c SHA256SUMS.txt
python -m magnum_opus replay
python -m unittest discover -s tests -v
python -m magnum_opus verify /path/to/restored-world.db
```
