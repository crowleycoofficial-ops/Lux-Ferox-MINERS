# CRITICA EXTERNA — lot 149 (v15.9)

Banc thermique discret synthétique, excès de température normalisé, ambiance fixe. Huit courbes prédéfinies y(t)=Σ a_i r_i^t, avec a_i≥0, Σ a_i=1, 0≤r_i≤1. Les références sont vérifiées par propagation itérative, 48 valeurs exactes. Pas de mesure physique, de durée dimensionnée ou de calibration matérielle.

Ajustement à t=0,1, évaluation à t=2,3,4,5. HOLD utilise y0. LINEAR extrapole y0+t(y1−y0). GEOMETRIC utilise y0(y1/y0)^t. TWO_MODES fixe r=1/2,3/4; les poids sont a=3y0−4y1 et b=y0−a; abstention si l'un est négatif. Les contraintes passives sont 0≤y(t)≤y0 et non-croissance. L'erreur moyenne est l'erreur absolue sur les quatre instants de test, rapportée seulement aux cas évalués; ne pas comparer sans tenir compte de la couverture.

Trois courbes partagent (1,5/8) mais leurs quatre valeurs futures diffèrent. Aucune indépendance physique ou statistique revendiquée. Le code est déterministe et sans dépendance externe nouvelle. Voir `BENCHMARK_OFFLINE.json` pour les fractions exactes et les cas.
