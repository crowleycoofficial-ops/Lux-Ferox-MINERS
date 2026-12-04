# CRITICA INTERNA — lot 148 (v15.8)

Audit borné des trois affirmations C147 et de leurs données : identité des propositions, révision, empreintes, portée, témoins recomptés et scores dans [0,1]. Le banc est synthétique. Un SHA-256 établit l'intégrité, pas la vérité ni l'attribution. Les tests incluent une révision fausse dotée d'une empreinte correcte.

## Identité du score de Brier
Pour Y ~ Bernoulli(p), E[(q−Y)^2] = p(1−q)^2+(1−p)q² = p−2pq+q² = p(1−p)+(q−p)^2. Le minimum est atteint uniquement lorsque q=p. L'identité ne permet pas de déduire un état caché. 35 contrôles rationnels (33 paires distinctes) dont 5 prévisions q=p ajoutées à la grille; les doublons éventuels ne sont pas indépendants.

Exécution depuis la racine : `python -m unittest discover -s tests -p test_epistemologia150_campaign.py -v`. Le rapport de référence est `BENCHMARK_OFFLINE.json`. Le rejeu complet passe par `python -m epistemologia_computationalis.campaign`.
