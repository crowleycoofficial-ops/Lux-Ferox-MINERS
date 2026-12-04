# DEVIATIO — Lot 143

Trois familles de lois sur les 256 séquences de huit bits : stable (deux états équiprobables), changement unique (six régimes équiprobables), bruit indépendant de probabilité 1/2. Les deux premières utilisent une fiabilité de 3/4. Comparaison MAP sous prior uniforme des familles. Un rapport de vraisemblance CHANGE/max(STABLE,FAIR_NOISE) peut être comparé à 1, 2 ou 4. Toute séquence a une probabilité positive dans chaque famille. La classification n’identifie donc jamais avec certitude le mécanisme. Ce banc ne mesure pas un détecteur en temps réel.

Exécution : `python -m memoria_adaptiva.campaign` (rejeu NIDUS complet). Tests ciblés : `python -m unittest discover -s tests -p test_metacognitio144_campaign.py -v`. Le rapport JSON contient des fractions exactes sous forme de chaînes.
