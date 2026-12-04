# CARTOGRAPHIA — lot 49 / v5.8

Cartographie hors ligne du corpus figé v5.7 : 43 benchmarks et 165 fichiers Python des 43 modules correspondants. Le manifeste `CORPUS_V57.json` contient les empreintes des 208 entrées. `engine.run()` produit deux graphes distincts : imports statiques (source → dépendance), et références structurées (fichier, pointeur JSON, empreinte du fichier et de la valeur). L'analyse AST ne charge pas les fichiers analysés en tant que modules. Les liens sont vérifiés par résolution et hachage. Les dépendances transitives et composantes mutuellement accessibles concernent seulement le graphe d'imports retenu.

Résultats : 116 arcs d'import sur 160 sites, aucune composante cyclique de taille > 1, 228 références explicites résolues vers 224 cibles distinctes. Les imports internes au même paquet, dynamiques, relatifs et hors corpus ne sont pas cartographiés. Les références implicites, hashes sans pointeur, citations textuelles et relations causales ne sont pas inférées. Le résultat ne mesure ni criticité opérationnelle ni indépendance scientifique. L'analyse n'est pas un audit de sécurité ni un inventaire exhaustif du logiciel.

Depuis la racine : `python -m lacuna.campaign` (démonstrateur des trois lots, hors ligne). `BENCHMARK_OFFLINE.json` contient les résultats complets.
