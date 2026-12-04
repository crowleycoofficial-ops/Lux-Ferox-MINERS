# 129 — PRAEDICTIO

Le corpus inédit comporte 64 graphes étiquetés sur les blocs (2,3) (exhaustif pour les arêtes interblocs), 128 sur (2,2,2), 128 sur (1,2,3), 64 sur (4,4). Les trois derniers ensembles sont des échantillons déterministes sans répétition des masques, comprenant vide et complet. Aucune arête interne dans le corpus inédit. Les permutations équivalentes ne sont pas dédupliquées. Les comparaisons portent sur le défaut matriciel et sa norme infinie induite.

Exécution depuis la racine : `python -m praedictio.campaign`. Tests : `python -m unittest discover -s tests -p test_abductio129_campaign.py -v`. Le rapport est déterministe, NIDUS conserve le rapport et trois résidus. Aucune découverte autonome, mesure de performance ou validation physique.
