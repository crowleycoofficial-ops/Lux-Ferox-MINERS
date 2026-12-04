# CORPUS SCIENTIFICUM — Lot 100

Inventaire figé de 99 benchmarks et 18 rapports historiques de la v10.9. SOURCES.json contient leurs chemins et empreintes d’octets. run() vérifie chaque empreinte et extrait uniquement les métadonnées. query(report, term) recherche dans les chemins et schémas, sans recherche sémantique. Les fichiers restent les sources de vérité. Les documents ne sont pas exécutés et leur exactitude scientifique n’est pas inférée de leur empreinte.

```sh
python -m emergentia_scientifica.campaign
python -m unittest discover -s tests -p test_synthesis102_campaign.py -v
```
