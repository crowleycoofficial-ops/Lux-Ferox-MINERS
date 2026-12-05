# Lot 76 — FIDELITAS (v8.5)

Trois représentations du système passif discret du lot 38, comparées au lot 73 : deux températures locales, moyenne pondérée et écart (deux variables), moyenne seule (une variable). Capacités 2 et 3 J/K ; pas 1 s ; 24 transitions ; 8 configurations. La moyenne m=(2x+3y)/5 et l'écart d=x-y évoluent indépendamment : m'=u m, d'=v d, avec u=1-a et v=u-5g/6. Reconstruction x=m+3d/5, y=m-2d/5. La référence est une itération locale exacte en fractions rationnelles. Les 200 états de référence correspondent exactement à la formulation modale. La moyenne conserve l'énergie excédentaire, mais son erreur locale peut atteindre 12 K. Ce banc ne valide pas un modèle physique continu.

Exécution depuis la racine : `python -m oeconomia_computationalis.campaign`. Résultats : `BENCHMARK_OFFLINE.json`.
