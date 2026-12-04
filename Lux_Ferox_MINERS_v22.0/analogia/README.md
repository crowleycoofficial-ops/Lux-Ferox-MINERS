# ANALOGIA — lot 37 / MINERS v4.6

Laboratoire hors ligne de transfert de méthodes mathématiques entre modèles civils et abstraits. Le catalogue est entièrement synthétique et partageable. La fragmentation représente seulement une restriction expérimentale de visibilité des entrées publiques, pas une frontière de sécurité ni un modèle d'accès à des informations classifiées.

## Exécution

Depuis la racine (environnement Python et dépendances des lots précédents) :

```sh
python -m analogia examples/lot37/request.json
python -m analogia.demo
python -m unittest discover -s tests -p test_analogia.py -v
```

## Contrat et méthode

Entrée unique `{"suite":"fixed_public_v1"}`. Trois méthodes du moteur HEURISTICA, chacune associée à un domaine d'origine : thermique (solution analytique), RC (RK4, 8 pas), décroissance abstraite (Euler, 32 pas). Cinq cibles fixes, dont deux contrôles négatifs (quadratique et thermique forcé). FORMALIS fournit les expressions normalisées et hypothèses; le moteur compare les expressions exactes, pas seulement les empreintes. L'équation commune est dy/dtau=-y, avec y(0)=1, tau=t/constante de temps positive. Le solveur HEURISTICA est appelé avec un rapport rationnel équivalent et son amplitude initiale est normalisée. L'amplitude et le temps sont ensuite exprimés dans les unités de la cible. Aucun transfert de dimensions physiques. Les valeurs sont comparées à exp(-tau) évaluée à 70 chiffres décimaux, aux trois instants tau=1/2,1,2. Tolérance illustrative absolue sur le rapport adimensionnel : 1e-6. Une méthode satisfaisant ce critère est qualifiée **sur ces trois points seulement**.

## Résultats

| Condition | Paires visibles | Paires compatibles | Paires qualifiées | Cibles qualifiées |
|---|---:|---:|---:|---:|
| Fragmentée | 3 | 3 | 1 | 1/5 |
| Commune | 15 | 9 | 3 | 3/5 |

Le catalogue et le critère sont identiques. La seule différence de la comparaison est la visibilité des méthodes. L'index commun expose six correspondances supplémentaires admissibles, dont deux qualifiées. Six paires sont incompatibles. Les trois méthodes sont réellement évaluées pour chaque cible compatible (27 évaluations); la comparaison de visibilité est effectuée sur ces résultats communs, elle ne mesure pas un gain CPU. Erreurs maximales adimensionnelles : analytique 1,243e-17, RK4 1,086e-5, Euler 8,546e-3. La méthode analytique satisfait le seuil fixé. La bibliothèque ne crée ni nouvelles méthodes ni découvertes scientifiques inédites. Les résultats ne sont pas généralisables à d'autres catalogues, et ne concernent pas les SAP réels.

## Persistance

`AnalogiaWorld` hérite de `FormalisWorld`; `run_analogia` conserve un rapport adressé par contenu, ses résidus, sa provenance FORMALIS et son coût nominal (1 unité de budget, non une unité CPU). Le rejeu recalcule et compare le rapport. Les incompatibilités et les méthodes hors tolérance sont conservées dans TERRIL. Les données de démonstration sont reproductibles sans accès réseau. Aucune validation physique, aucune recherche externe, aucune connexion à des agents ni à des systèmes industriels. Les substitutions de variables sont déclarées par FORMALIS, non découvertes automatiquement. La tolérance et les méthodes sont fixes. Les analogies partielles ne sont pas résolues, et la recombinaison de modèles ou l'indexation dans le STOCKPILE historique reste à développer.
