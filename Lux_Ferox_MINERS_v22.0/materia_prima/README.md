# MATERIA PRIMA — Lot 25 / v3.4

Prototype hors ligne de bilan matière-énergie pour un flux civil sec fictif de papier, verre et autres matières. Il ne modélise ni la chimie ni une machine de tri réelle. Les coefficients sont des déclarations synthétiques, non des mesures. Les lots antérieurs restent intacts.

## Exécution

Depuis la racine (environnement Python et dépendances des lots précédents) :

```sh
python -m materia_prima compare examples/lot25/request.json
python -m materia_prima run examples/lot25/request.json
python -m materia_prima demo work/materia25
python -m materia_prima verify work/materia25/materia.sqlite3
python -m unittest discover -s tests -p test_materia_prima.py -v
```

Le répertoire du démonstrateur doit être neuf. Les rapports JSON sont reproductibles; aucun service ou matériel externe n'est actionné. Voir le benchmark fourni pour les deux branches persistantes.

## Contrat et bilan

`materia.report.v1` conserve les entrées, la matrice déclarée, les masses de chaque constituant dans chaque bac et les résidus, les coûts en joules, le rapport ENERGIA, les hypothèses, les contrôles et les indicateurs de pureté et récupération (fractions exactes, approximation décimale, null si dénominateur nul).

Pour chaque constituant c, m(c) = m(papier,c) + m(verre,c) + m(résidu,c). Pour chaque passage, les affectations aux deux bacs sont arrondies à l'entier inférieur en grammes; le reste revient au résidu. La seconde passe traite uniquement le résidu de la première. Les contaminants des bacs sont des observations de qualité, pas de nouveaux stocks à additionner au bilan. Aucun élément chimique ni transformation moléculaire n'est représenté.

Les coûts de tri et le besoin thermique auxiliaire sont des coefficients déclarés en J/g. Le coût électrique de tri est distinct de la chaleur et du coût électrique du service thermique. Le profil de demande est calculé à partir de la masse prévue à chaque passage puis transmis au vrai moteur ENERGIA avec deux intervalles, stockage initial nul et températures fixes. Une source trop froide ne peut pas fournir directement ce service. Le bilan matière est un plan conditionnel : si la chaleur manque, les masses prévues restent visibles mais le plan est marqué non réalisable selon les ressources déclarées. Ce service thermique est un proxy, pas un modèle de séchage ni de machine. Le budget électrique de tri est indépendant du plafond électrique du service thermique. Le bilan de chaleur ne comprend pas la dissipation du moteur de tri.

## Banc synthétique

| Indicateur | Simple | Recirculation |
|---|---:|---:|
| Masse entrante (g) | 1000 | 1000 |
| Matière correctement triée (g) | 735 | 851 |
| Masse totale dans les bacs (g) | 776 | 911 |
| Résidu (g) | 224 | 89 |
| Électricité du tri (J) | 12000 | 14688 |
| Chaleur auxiliaire (J) | 40000 | 48960 |
| Électricité auxiliaire (J) | 0 | 0 |

Le cas froid (300 K pour un besoin à 313 K) exige 48960 J électriques supplémentaires en recirculation. Les 3 bilans par constituant et celui d'ENERGIA ferment exactement. Les rapports ne constituent aucune validation physique. Le registre NIDUS conserve les résidus et la composition des contaminations; le rejeu vérifie le rapport et ne débite pas de nouvelle unité logique. Le TERRIL historique et STOCKPILE ne sont pas automatiquement alimentés.

## Périmètre

Un ou deux passages, trois constituants fixes, masse totale 1 à 1 000 000 g. Pas de cinétique, de cristallographie, de transitions de phase, de stœchiométrie chimique, de calcul d'équilibre, de réseau matériel général, d'optimisation ou de couplage thermique réciproque. Les limites de ce modèle ne doivent pas être interprétées comme des lois physiques générales. Les unités logiques de calcul ne sont pas des joules. Aucun déploiement.
