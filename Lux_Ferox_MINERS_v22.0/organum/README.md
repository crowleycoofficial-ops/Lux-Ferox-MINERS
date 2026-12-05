# ORGANUM — lot 28 / v3.7

Banc hors ligne d'intégration civile. Un plan de tri sec papier/verre (MATERIA PRIMA) appelle ENERGIA pour son service de chaleur auxiliaire. En parallèle, une serre idéale distincte (CYBERNETICA) produit des observations partagées entre plusieurs encodages INFORMATIO grâce au cache COMPUTATIO. Les deux services partagent un plafond électrique **comptable** ; aucune liaison thermique réelle entre serre et tri n'est postulée. Ni matériel, ni réseau, ni agent LLM, ni déploiement.

## Reproduction

Depuis la racine, dans l'environnement des lots précédents :

```sh
python -m organum run examples/lot28/request.json --cache work/thermal-cache.db
python -m organum demo work/organum28
python -m organum verify work/organum28/organum.sqlite3
python -m unittest discover -s tests -p test_organum.py -v
sha256sum -c SHA256SUMS.txt
```

Le démonstrateur exige un répertoire neuf. Le rapport scientifique `organum.report.v1` est indépendant des temps mesurés et de l'état du cache. Les objets des moteurs sont conservés par empreinte dans NIDUS, le graphe identifie leur provenance, et les résidus sont des références, jamais de nouveaux stocks. Les reçus opérationnels COMPUTATIO sont retournés par l'appel et enregistrés dans le benchmark JSON, pas dans la base NIDUS. Un rejeu de branche vérifie les objets et les encodages sans rappeler le solveur ; une vérification scientifique complète recalcule chaque jeu thermique distinct une fois et les plans matière. Le cache est local et non signé. Il ne garantit pas la sécurité contre un adversaire réécrivant la base et ses empreintes.

## Contrats et limites

- Masse : grammes entiers, bilan par constituant, aucun mélange entre scénarios alternatifs. Le plan de tri est hypothétique, même s'il est réalisable selon les coefficients déclarés.
- Énergie : électricité de tri + électricité auxiliaire + chaleur injectée dans la serre (chauffage résistif idéal supposé). La chaleur auxiliaire récupérée n'est pas ajoutée à l'électricité ; le rapport ENERGIA imbriqué n'est pas compté deux fois. Bilans des deux services distincts. La somme électrique est un bilan de demande, pas une simulation de réseau, ni un bilan thermodynamique global ; pas de synchronisation des horizons (2 h et 3 h), pas de dissipation du moteur de tri. Le plafond commun signale une insuffisance sans modifier les résultats ou allouer les ressources.
- Information : 1 à 4 encodages alternatifs du même rapport, pas de réplications indépendantes, tailles des charges utiles et non du stockage complet. Les pertes et indices manquants restent accessibles.
- Calcul : appel réel au cache thermique COMPUTATIO, comparaison par empreinte. Les appels à froid/chaud et les temps CPU/muraux sont dans les reçus opérationnels ; aucune conversion en joules, pas de mutualisation automatique des autres solveurs. Le coût logique de branche est steps+2+nombre d'encodages, indépendamment de la chaleur ou du cache. L'adaptateur `informatio.engine.run_from_thermal` prend un rapport de confiance déjà vérifié ; `run` historique reste compatible. L'intégrité cryptographique n'est pas une validation physique.
- TERRIL : références aux résidus existants et au déficit de budget ; pas d'optimisation, de réinjection automatique dans STOCKPILE ou TERRIL historique. Aucun filtrage de résultats selon leur conformité à une hypothèse.

## Banc

4 branches, 16 demandes de calcul thermique équivalentes, 1 appel réel de production à froid et 0 dans les trois autres branches, puis 1 recalcul indépendant lors de la vérification complète. Voir BENCHMARK_OFFLINE.json pour les masses, bilans et reçus. 0 validation physique. Les mesures de temps ne sont pas extrapolables à des systèmes lourds.
