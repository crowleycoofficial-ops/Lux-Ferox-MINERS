# MEMORIA ADAPTIVA — Lot 144

Six filtres causaux sur douze scénarios de huit observations. La fenêtre k réinitialise à 1/2 et ne retient que k observations, observation courante incluse. MIXTURE met à jour les poids de trois modèles h=0,1/8,1/2 à partir des vraisemblances prédictives, avec poids initiaux égaux. Tous supposent une observation fiable à 3/4, même dans les quatre scénarios supplémentaires à fiabilité 1/2 ou 9/10. Les coûts sont des comptes de trajectoires, pas des mesures CPU. Les données restent synthétiques. Le score de Brier état mesure le posterior contre l’état caché; le Brier prédictif mesure la probabilité avant observation contre le bit à venir. Les groupes sont équipondérés.

Exécution : `python -m memoria_adaptiva.campaign` (rejeu NIDUS complet). Tests ciblés : `python -m unittest discover -s tests -p test_metacognitio144_campaign.py -v`. Le rapport JSON contient des fractions exactes sous forme de chaînes.
