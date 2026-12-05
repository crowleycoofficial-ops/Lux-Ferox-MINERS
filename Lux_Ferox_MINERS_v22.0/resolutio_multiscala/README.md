# 96 — RESOLUTIO MULTISCALA

Comparaison temporelle, pas raffinement spatial. Sélection de la plus petite résolution admissible dont une borne exacte est <= 0,25 K, avant calcul de la sortie de référence. Deux applications du Laplacien partagées. 30 cas : 8 à deux pas, 8 à quatre pas, 14 à huit pas, soit 160 applications contre 240. Comparaison sur les 24 cas hérités : 126 contre 140 au lot 93. La vérification indépendante des sorties est effectuée après sélection. TIMING.json inclut le coût des bornes, à cache chaud et froid. Ce coût peut annuler les économies. Les coûts de persistance et de vérification ne sont pas inclus. Le journal conserve les retours à la référence et les limites du banc.

Banc thermique synthétique, capacités égales, conductances fixes, sans validation physique ni mesure énergétique.

`python -m resolutio_multiscala.campaign`

`python -m resolutio_multiscala.timing`

`python -m unittest discover -s tests -p test_resolution_campaign.py -v`
