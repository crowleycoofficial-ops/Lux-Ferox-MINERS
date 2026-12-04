# 46 — MEMORIA SCIENTIFICA

Corpus fermé v5.4 : 40 fichiers BENCHMARK_OFFLINE.json, 175 occurrences de résidus, 115 contenus distincts. Chaque référence contient le chemin relatif, le SHA-256 du fichier, un pointeur JSON et le condensat canonique de la valeur. Les occurrences ne sont pas fusionnées : une répétition n’est pas une preuve indépendante. Le catalogue ne couvre ni toutes les données du projet ni les résidus qui ne sont pas explicitement présents dans des tableaux `residues`. Aucun réseau, aucune acquisition externe.

## Reproduction

```sh
python -m revalorisatio.campaign
python -m unittest discover -s tests -p test_archive_review.py -v
```

`BENCHMARK_OFFLINE.json` — fixed offline result. `examples/lot48/REPORT.json` — composite persistent replay report.
