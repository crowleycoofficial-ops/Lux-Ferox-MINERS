# AUTONOMIA COLLECTIVA — lot 22 (v3.1)

Laboratoire borné d'organisation d'un atelier numérique pour le graphe fixe de 24 calculs d'isolation civile de NOOSPHERA. Aucun agent LLM, réseau, contrôle matériel ni exécution de tâches arbitraires. Les résultats sont conditionnels au modèle thermique idéal.

## Reproduction (depuis la racine)

Les dépendances sont celles de `virtual_labs/requirements.txt`.

```sh
python -m autonomia_collectiva run examples/lot22/request.json
python -m autonomia_collectiva compare examples/lot22/request.json --seeds 0 1 2 3 4 5 6 7 8 9
python -m autonomia_collectiva demo work/lot22
python -m autonomia_collectiva verify work/lot22/collectiva.sqlite3
python -m unittest discover -s tests -p test_collectiva.py -v
```

Le répertoire du démonstrateur doit être neuf. `run` et `compare` acceptent uniquement le contrat fermé `policy seed budget rounds outage`. La comparaison exécute les quatre politiques avec et sans indisponibilité de l'unité 0 aux cycles 3–5; 10 graines appariées dans le benchmark livré. Quatre unités, 40 unités nominales de coût, 10 cycles maximum. Les coûts sont fictifs, stationnaires, distincts selon unité et niche; le maillage fin ajoute une unité. Ils ne mesurent ni énergie ni temps réel. Toutes les politiques respectent les mêmes ressources et dépendances. Les réservations sont séquentielles, sans double appel au solveur; les calculs numériques sont exécutés avec un véritable ThreadPoolExecutor de quatre threads maximum. Cela ne constitue pas un système distribué ni une preuve d'accélération. La disponibilité est simulée et ne représente pas une panne réelle.

Politiques: `central` (référence gloutonne, coûts connus, pas d'optimum global), `fixed` (préférences volontairement mal ajustées), `fixed_aligned` (préférences fixes adaptées aux coûts connus), `adaptive` (moyenne des coûts nominaux observés par unité et niche, stimulation et 20% d'exploration). L'adaptation ne modifie ni code, ni solveur, ni capacités; les profils de coût ne varient pas pendant l'expérience. Les contrôles analytiques et de raffinement conditionnent la réussite. Les exceptions et tâches non résolues deviennent des résidus. Les résultats, historiques et coûts observés persistent dans NIDUS, le rejeu vérifie les empreintes et les rapports. Le rejeu logique ne débite pas de nouveau coût mais réexécute les calculs. Pas d'inférence statistique, ni validation physique. Le graphe reste fixe, les niches ne sont pas créées et le TERRIL historique n'est pas entièrement raccordé.

`BENCHMARK_OFFLINE.json` contient les 80 lignes de comparaison, quatre rapports de branche résumés, le reçu de rejeu et les contrôles d'intégrité. Le résultat défavorable à l'adaptation par rapport aux références informées est conservé. Le protocole est descriptif: les références informées disposent de connaissances supplémentaires sur les coûts; la comparaison avec les préférences mal ajustées ne démontre pas une supériorité générale de l'adaptation.
