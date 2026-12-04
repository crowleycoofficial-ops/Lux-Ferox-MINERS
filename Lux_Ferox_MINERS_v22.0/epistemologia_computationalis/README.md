# EPISTEMOLOGIA COMPUTATIONALIS — lot 150 (v16.0)

Intégration bornée de la critique interne du lot 147 et du nouveau banc thermique. Quatre propositions C150 fixes sont évaluées sur les huit courbes prédéfinies. Chaque révision conserve le hachage de la proposition, du corpus et des lignes témoins. Statuts HYPOTHESIS, REFUTED, NOT_REFUTED_ON_CORPUS. Une abstention ne compte ni comme réussite ni comme réfutation. Aucun statut de preuve universelle n'est déduit de l'absence de contre-exemples.

NIDUS : `python -m epistemologia_computationalis.campaign` construit une base temporaire, exécute la chaîne historique et le lot 150, rouvre la base, vérifie le rapport et les trois résidus TERRIL, puis affiche le rapport. Le registre ne modifie ni le code des modèles ni les données historiques. Il n'interprète pas de propositions arbitraires. Pas d'agent autonome ni de validation physique.

Tests : `python -m unittest discover -s tests -p test_epistemologia150_campaign.py -v`. Le rapport `examples/lot150/REPORT.json` contient le rejeu complet s'il est disponible; `BENCHMARK_OFFLINE.json` contient les résultats spécifiques au lot 150.
