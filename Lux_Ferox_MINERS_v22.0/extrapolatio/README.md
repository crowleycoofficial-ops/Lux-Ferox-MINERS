# Lot 92 — EXTRAPOLATIO

Le résidu P3(z)-(1-z/8)^8 du polynôme du lot 90 est encadré par les coefficients de Bernstein sur 32 sous-intervalles rationnels de chacun des domaines [0,2], [0,4], [0,6], [0,8]. La propriété d'enveloppe convexe fournit une borne supérieure sur tout l'intervalle ; les valeurs aux extrémités fournissent une borne inférieure échantillonnée du supremum. Le Laplacien symétrique a son spectre dans [0,2*dmax]. Comme le résidu s'annule à zéro, la norme euclidienne du profil centré multipliée par la borne spectrale majore l'erreur locale maximale. Les comparaisons de tolérance utilisent les carrés exacts, pas des racines flottantes. Non-certification ne signifie pas échec.

`python -m surrogatus_hybridus.campaign` ; BENCHMARK_OFFLINE.json. Pas de validation physique ni de preuve machine externe.
