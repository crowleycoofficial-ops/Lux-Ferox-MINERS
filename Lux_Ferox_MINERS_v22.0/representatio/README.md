# REPRESENTATIO — lot 62 (v7.1)

Compare cinq représentations invariantes par rotation et réflexion : cardinalité, plus grand intervalle circulaire entre points successifs, multiensemble trié des quatre intervalles, autocorrélation et classe canonique complète. Les intervalles sont exprimés en positions discrètes ; leur somme vaut douze.

`partition((name, ...))` regroupe les classes de même signature ; `metrics()` calcule le nombre de signatures, de classes isolées, la taille du plus grand groupe, les entropies et la probabilité d'une reconstruction unique. Deux distributions initiales distinctes sont considérées : uniforme sur les 29 classes et uniforme sur les 495 sous-ensembles étiquetés. La seconde pondère les classes par la taille de leur orbite. Pour une observation déterministe Y=f(X), H(X)=H(Y)+H(X|Y). Les entropies sont évaluées en virgule flottante ; les partitions sont exactes.

Nombre de signatures : 1, 7, 15, 28, 29 respectivement. L'autocorrélation laisse H(X|Y)=2/29 bit pour les classes équiprobables, contre 48/495 bit pour les sous-ensembles équiprobables. Il s'agit de moyennes sur les observations, pas d'une mesure universelle de perte. Le groupe homométrique seul conserve un bit d'ambiguïté sous les deux distributions.

Aucune mesure de stockage, de temps CPU ou de performance d'un réseau neuronal. Les hypothèses probabilistes ne sont pas estimées sur des données historiques. Voir `BENCHMARK_OFFLINE.json` et `python -m complementaritas.campaign`.
