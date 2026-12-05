# Lot 136 — ROBUSTITAS BAYESIANA (v14.6)
35 priors strictement positifs sur quatre SCM du lot 132 : poids entiers positifs de somme 8, normalisés par 8. Quatre allocations fixes de coût nominal 8, 140 évaluations exactes des vraisemblances ; entropies flottantes. Les gagnants sont calculés uniquement parmi ces quatre allocations ; aucune optimalité globale revendiquée. Les bras élémentaires sont comparés par bit/coût. Les priors ne mesurent ni l’ego ni la rigidité humaine.

Exécution : `python -m unittest discover -s tests -p test_robustitas138_campaign.py -v`. Le rapport de campagne est produit par `python -m validatio_transversalis.campaign`.
