# Lot 43 — ADAPTATIO (v5.2)

Deux expériences distinctes : sélection d'une grille spectrale parmi 24, 48, 96, 192 cellules selon une référence continue connue et une erreur absolue maximale de 0,005 (avec même signe), puis approximation linéaire par points sélectionnés des champs déjà calculés à 48 cellules, t=40, dt=0,01. Le point de fermeture périodique n'est pas compté deux fois. L'ajout itératif du point d'erreur maximale cesse à 0,01 sur les échantillons originaux. Comparaison à des sous-grilles uniformes emboîtées dans les 48 points (pas 12, 8, 6, 4, 3, 2, 1).

Résultats : modes 2, 3, 4 sélectionnés à 24, 48, 96 cellules respectivement ; 44, 44, 8 points conservés pour représenter leurs champs, contre 48, 48, 8 en uniforme. Les indices et valeurs sont nécessaires : pas de revendication de compression en octets. L'erreur entre échantillons n'est pas bornée ; pas de solveur PDE adaptatif ni d'économie CPU mesurée. La sélection dépend d'une référence analytique disponible et ne généralise pas à des modèles inconnus. Le mode 4 reste un artefact linéaire de grille grossière.

Exécution commune depuis la racine : `python -m morphogenesis_ii.campaign`. Benchmark JSON complet ; le fichier request.json documente le profil fixe, pas une CLI autonome. Aucun appel réseau, aucune validation physique.
