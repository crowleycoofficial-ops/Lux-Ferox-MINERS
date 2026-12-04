# Lot 77 — TRANSITIO (v8.6)

Le banc passe irréversiblement du modèle modal au modèle moyen au premier pas où 3|d|/5 ≤ tolérance. Dans les quatre régimes fixés, 0 ≤ v ≤ 1 : l'erreur ne peut donc augmenter ensuite. Les tolérances sont 1 K et 0,1 K ; 16 essais. Aucun basculement si la condition n'est pas satisfaite avant le pas 24. Le passage conserve l'énergie mais détruit l'écart. Les états (20,0) et (8,8) ont la même moyenne 8 K ; la reconstruction à écart nul n'est pas une inversion. Garder l'écart rétablit l'inversion mais conserve deux variables. Pas de changement de régime après basculement dans ce banc, ni de raffinement adaptatif général.

| Régime (gradient) | Tolérance K | Pas de basculement | Erreur max K | Transitions moyenne seule |
|---|---:|---:|---:|---:|
| isolated | 1 | — | 0 | 0 |
| isolated | 1/10 | — | 0 | 0 |
| coupled | 1 | 11 | 0.918643905 | 13 |
| coupled | 1/10 | 21 | 0.0888322761 | 3 |
| ambient | 1 | 19 | 0.949148692 | 5 |
| ambient | 1/10 | — | 0 | 0 |
| composite | 1 | 7 | 0.702331962 | 17 |
| composite | 1/10 | 12 | 0.0924881596 | 12 |
