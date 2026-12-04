# EMERGENTIA — Lot 39 / v4.8

## Objet et reproduction
Banc hors ligne à catalogue fixe, sans données externes, consacré aux formes normales adimensionnelles. Exécuter depuis la racine du dépôt (même environnement Python que les lots précédents) :

```sh
python -m emergentia examples/lot39/request.json
python -m emergentia.demo
python -m unittest discover -s tests -p test_emergentia.py -v
```

Le premier appel produit le rapport JSON, le second vérifie la persistance dans une base temporaire. Le benchmark livré est le résultat du second. Les empreintes identifient les contenus, ne sont pas des signatures. La tolérance de vérification est 2e-6 (norme euclidienne des états adimensionnels), pas une tolérance physique universelle.

## Modèles et méthodes
Fourche supercritique : x'=mu*x-x^3. Plan : x'=(mu-r²)x-omega*y, y'=(mu-r²)y+omega*x, r²=x²+y². La réduction radiale donne r'=mu*r-r³ et, pour r>0, theta'=omega. Pour r0>0, la solution de référence est r(t)=r0*exp(mu*t)/sqrt(1+r0²*expm1(2*mu*t)/mu) si mu!=0, sinon r0/sqrt(1+2*r0²*t). L'origine est invariante. RK4 classique, pas 0,05, durée 20, 400 transitions par expérience, référence analytique à chaque pas, échantillonnage de l'historique à chaque unité de temps. La référence est évaluée en virgule flottante, non en arithmétique certifiée. Les classifications asymptotiques résultent de l'équation radiale et non du seul temps de simulation.

## Résultats
16 expériences : neuf scalaires (mu=-1,0,1 et x0=-0,25,0,+0,25), six planaires (mu=-1,0,1, omega=0,1, état initial (0,25,0)), et contrôle de l'origine instable (mu=1, omega=1). Pour x0=0,25, les rayons finaux scalaires sont 4,99904e-10, 0,133630621, et presque 1. Pour le cas planaire mu=1, omega=1, rayon final 0,999999802, 3,183098749 tours; omega=0 donne un cercle d'équilibres, pas un cycle. Erreur maximale sur 6416 comparaisons : 7,33604e-7. 6400 transitions, 336 états enregistrés. Pour mu=0, le retour vers zéro est algébrique, et l'origine reste asymptotiquement stable malgré la dérivée linéaire nulle. L'origine exactement nulle reste nulle même pour mu>0; cela n'est pas une preuve de stabilité. La fourche a deux équilibres stables non nuls pour mu>0; le plan avec omega=1 possède un cycle limite stable. Les paramètres et régimes sont prédéfinis, pas inférés automatiquement.

## Intégration et limites
EmergentiaWorld hérite de SynthesisWorld. Le rapport, les deux cas d'origine instable invariante et une note de périmètre sont persistés avec des empreintes. Le rejeu recalculé est distinct d'une réplication expérimentale. Le coût nominal NIDUS d'une unité n'est ni du temps CPU ni de l'énergie. Aucun appel aux solveurs thermiques anciens, contrôle physique, motif spatial, chaos, bruit, détection automatique de bifurcation ou déploiement. Ce banc ne mesure ni intelligence ni émergence cognitive. Les oscillations représentent une forme normale abstraite, sans bilan énergétique physique. Les tests vérifient notamment symétrie, stabilité prévue par les équations, convergence RK4, référence indépendante, persistance et refus des états de branche périmés.
