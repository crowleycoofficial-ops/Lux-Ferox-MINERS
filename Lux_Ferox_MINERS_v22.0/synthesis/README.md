# SYNTHESIS — lot 38 / MINERS v4.7

Banc hors ligne fixe de composition de deux cellules thermiques passives idéales. Le moteur associe deux primitives : échange de chaleur interne et refroidissement vers une ambiance commune. Il n'exécute ni code externe ni composition arbitraire.

## Exécution

Depuis la racine, avec l'environnement des lots précédents :

```sh
python -m synthesis examples/lot38/request.json
python -m synthesis.demo
python -m unittest discover -s tests -p test_synthesis.py -v
```

Entrée unique : `{"suite":"fixed_passive_v1"}`. Le rapport `synthesis.report.v1` comporte les contrats de ports, huit historiques de simulation, les métriques et les résidus. Les quantités exactes sont sérialisées comme chaînes rationnelles ; les métriques finales en virgule flottante sont des résumés.

## Modèle et vérification

Deux capacités fixes C_A=2 et C_B=3 J/K ; excès de température y par rapport à 293 K. Pas de temps h=1 s, durée 24 s. Conductance d'échange g=0 ou 1/4 W/K ; taux de perte vers l'ambiance a=0 ou 1/8 s^-1 (conductances ambiantes a*C_i). Deux profils initiaux (20,0) et (8,8) K ont la même énergie excédentaire, 40 J.

Sur chaque pas, q=h*g*(y_A-y_B) et L_i=h*a*C_i*y_i. Les deux cellules reçoivent simultanément les variations -q-L_A et q-L_B. L'énergie excédentaire des cellules plus celle cédée à l'ambiance reste exactement constante. Tous les états sont évalués en fractions. Les flux internes signés sont enregistrés une fois, les pertes ambiantes séparément. Le contrôle par port compare un contrat fixe (grandeur chaleur en J, horloge, référence, sens) ; il ne valide pas une interface industrielle réelle.

Vérification indépendante du pas discret par changement de variables : m=(C_A*y_A+C_B*y_B)/(C_A+C_B), d=y_A-y_B. Les facteurs d'évolution sont 1-h*a et 1-h*(a+g*(1/C_A+1/C_B)). Les 200 états sont comparés exactement à ces deux modes. FORMALIS fournit la provenance de l'équation scalaire normalisée et ANALOGIA appelle réellement la solution exponentielle de HEURISTICA pour évaluer la contrepartie continue aux taux correspondants (mode constant traité séparément). La différence finale est une erreur de discrétisation et d'arrondi ; elle n'est pas une erreur de conservation.

## Résultats (gradient, 24 s)

| Configuration | Énergie finale (J) | Écart A/B (K) | Erreur finale max vs continu (K) |
|---|---:|---:|---:|
| Isolée | 40 | 20 | 0 |
| Couplée | 40 | 0,0734593 | 0,0367798 |
| Ambiance seule | 1,6227562 | 0,8113781 | 0,1843633 |
| Composite | 1,6227562 | 0,0011881 | 0,0770580 |

Le modèle composite n'évacue pas davantage de chaleur que l'ambiance seule dans ce banc : le taux ambiant est identique pour les deux cellules, donc le mode moyen est indépendant de l'échange interne. Le couplage modifie le mode différentiel. Les profils uniformes restent uniformes. Les 192 transitions et 200 états ont des bilans exacts ; quatre contre-exemples de contrats de port sont rejetés (unité, horloge, sens, référence). L'évaluation continue flottante peut produire un résidu de cancellation de l'ordre de 1e-16 K près de zéro.

## Persistance et limites

`SynthesisWorld` hérite de `AnalogiaWorld`. Le rapport commun est stocké par contenu, les résidus (ports incompatibles, écarts de discrétisation et périmètre) sont référencés dans TERRIL ; coût nominal d'une unité, non une mesure CPU. Le rejeu recalcule et compare le rapport. Le démonstrateur est local, sans réseau. Les cellules, couplages et paramètres sont fixes et déclarés ; il n'y a pas de génération automatique de modèles, de preuve générale, de validation matérielle ou de conclusion sur des phénomènes émergents généraux. Aucun déploiement. La réduction modale exacte concerne uniquement ce modèle linéaire et ce choix de pertes proportionnelles aux capacités. Le modèle continu est distinct du modèle discret. Le contrôle des ports n'est pas une preuve de compatibilité physique complète.
