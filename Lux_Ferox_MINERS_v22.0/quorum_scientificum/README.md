# QUORUM SCIENTIFICUM — lot 67 / v7.6

Énumération des 256 sous-ensembles de huit lectures pour chacun des deux profils. Dix paires minimales suffisent pour le gradient; aucune combinaison pour le profil uniforme.

## Banc commun
Deux cellules de capacité unitaire, excès initiaux entiers 0 à 8 K, couplage discret g dans {1/8, 1/4}. À un pas, A1=(1−g)A0+g B0, B1=g A0+(1−g)B0. Le total est la somme des excès (numériquement égale à l’énergie excédentaire en J pour des capacités de 1 J/K). Profil de gradient (6,4,1/4), uniforme (5,5,1/4). Aucune entrée réelle, acquisition externe ou validation physique. Les huit lectures sont des fonctions mathématiques fixes; les familles déclarées ne démontrent pas l’indépendance expérimentale. Le catalogue n’est pas un espace continu. Les bornes de mesure sont déterministes, pas des probabilités.

## Exécution
Depuis la racine : `python -m quorum_veritas.campaign` et `python -m unittest discover -s tests -p test_quorum_campaign.py -v`. Le rapport JSON du module est `BENCHMARK_OFFLINE.json`. Le rapport composite est `examples/lot69/REPORT.json`. La persistance NIDUS vérifie les empreintes, le rejeu et les résidus. Les calculs de vérification ont un coût même en cas de réutilisation idempotente.
