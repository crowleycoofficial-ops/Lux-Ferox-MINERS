# INVERSIO — lot 61 (v7.0)

Problème inverse fini : quatre positions occupées sur un cercle discret à douze positions. Le catalogue est construit en énumérant les 495 sous-ensembles et en quotientant les rotations et réflexions par la fonction canonique de COGNITIO GEOMETRICA (lot 60). Les 29 classes et leur multiplicité sont conservées. Il ne s'agit ni de localisation réelle ni de reconstruction archéologique validée.

`invert(observed)` reçoit sept comptes d'autocorrélation (décalages 0 à 6), entiers de 0 à 4 ou `None` pour une valeur inconnue. Les décalages 7 à 11 sont redondants par symétrie. Retourne toutes les classes compatibles, y compris une liste vide pour une observation contradictoire. Aucune valeur inconnue n'est imputée. `catalog()` retourne les classes et leurs multiplicités. `run()` produit les étapes de reconstruction du motif du lot 60, le groupe homométrique et un contre-exemple contradictoire.

Résultats : 29 → 29 → 12 → 6 → 3 → 3 → 2 → 2 classes compatibles en ajoutant les sept comptes dans l'ordre. Les deux classes finales ont chacune 24 configurations orientées. L'autocorrélation exacte ne suffit pas à les départager.

Périmètre : catalogue fixe, comptes entiers exacts, aucun bruit à cette étape, aucune extrapolation à des images réelles. La référence du lot 60 est recalculée et son empreinte canonique figure dans le rapport. Exécution de la campagne : `python -m complementaritas.campaign`.
