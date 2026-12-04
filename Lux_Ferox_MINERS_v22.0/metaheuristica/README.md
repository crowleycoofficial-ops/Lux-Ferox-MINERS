# 146 — METAHEURISTICA

Sélection fixe par score de Brier moyen sur les douze scénarios historiques, puis évaluation sur huit scénarios distincts. Quatre familles symétriques : stable à 60 %, double rupture à 85 %, double rupture à 60 %, rupture tardive à 75 %. Les 256 séquences sont pondérées exactement par scénario. Les modèles supposent tous une fiabilité de 75 %. L’oracle par cas est un diagnostic a posteriori et ne constitue pas un sélecteur utilisable.

## Reproduction

Depuis la racine : `python -m autocorrectio.campaign` ; `python -m unittest discover -s tests -p test_reflexiva147_campaign.py -v`. Le rapport JSON contient des fractions sous forme de chaînes. Banc synthétique fini, pas de validation humaine, pas de modification autonome de code, pas de mesure énergétique.
