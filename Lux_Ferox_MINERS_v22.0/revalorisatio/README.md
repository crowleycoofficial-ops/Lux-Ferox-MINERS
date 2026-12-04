# 48 — REVALORISATIO

Deux réemplois ciblés : vérification du contre-exemple du mode 4 sur 72 et 144 cellules, et mesure de la taille des représentations des trois champs archivés. Les six signes concordent avec la référence continue et la formule scalaire indépendante concorde à 3,56e-15 près. Le format dense contient 48 doubles (384 octets). Le format indexé contient un octet d’indice et huit octets de valeur par échantillon distinct, sans en-tête et avec point périodique final implicite : 396, 396 et 72 octets. Décodage et interpolation sont vérifiés sur les points originaux. Ce résultat ne mesure ni compression générale ni économies CPU. Aucun nouveau calcul non linéaire, aucune mesure physique.

## Reproduction

```sh
python -m revalorisatio.campaign
python -m unittest discover -s tests -p test_archive_review.py -v
```

`BENCHMARK_OFFLINE.json` — fixed offline result. `examples/lot48/REPORT.json` — composite persistent replay report.
