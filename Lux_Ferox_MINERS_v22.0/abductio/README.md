# 127 — ABDUCTIO

Compare quatre hypothèses explicatives du défaut de commutation sur les 211 graphes historiques. Les noms de code sont zero (NULLA), legacy (LEGACY), pooled (TOTALIS), pairwise (RELATIONALIS). Le modèle pooled répartit uniformément le degré externe entre les destinations. La référence calcule directement PA−BP avec A=I−L/8, P moyenne par bloc, S prolongement constant, B=PAS. Les identités sont vérifiées en Fraction.

Exécution depuis la racine : `python -m praedictio.campaign`. Tests : `python -m unittest discover -s tests -p test_abductio129_campaign.py -v`. Le rapport est déterministe, NIDUS conserve le rapport et trois résidus. Aucune découverte autonome, mesure de performance ou validation physique.

## Justification analytique

Pour j dans le bloc b, h_a = |C_a|, on note d[j,a] le nombre de voisins dans C_a, et c[j,a] = d[j,a] - moyenne_{i dans C_b} d[i,a] pour a != b. On pose c[j,b]=0. Si a != b, l'entrée (a,j) de PA est d[j,a]/(8h_a). L'entrée correspondante de BP est moyenne_{i dans C_b} d[i,a]/(8h_a). Si a=b, les arêtes internes disparaissent de la somme des colonnes du Laplacien sur le bloc; les termes diagonaux d'identité s'annulent dans PA-BP. Le défaut vaut donc -sum_{b' != a} c[j,b']/(8h_a) pour j dans C_a, et c[j,a]/(8h_a) sinon. Ainsi la commutation équivaut à c[j,a]=0 pour toute destination externe. La norme induite infinie est le maximum des sommes absolues des lignes; choisir les signes d'une ligne maximisante donne un témoin exact dans la boîte unité. Ce résultat porte sur un pas de la dynamique discrète, non sur l'erreur cumulée ni sur un système physique mesuré.
