# CALIBRATIO — Lot 142

Calibration exacte sur un ensemble de régimes fixes équipondérés. Les dix classes sont [j/10,(j+1)/10), la dernière inclut 1. ECE = somme des écarts absolus entre masse de probabilités et masse de vérités dans chaque classe. Le calcul à probabilités distinctes évite les compensations entre valeurs différentes. Un ECE nul ne garantit ni résolution ni précision. Les postérieurs concernent l’état caché après observation, non une prédiction future.

Exécution : `python -m memoria_adaptiva.campaign` (rejeu NIDUS complet). Tests ciblés : `python -m unittest discover -s tests -p test_metacognitio144_campaign.py -v`. Le rapport JSON contient des fractions exactes sous forme de chaînes.
