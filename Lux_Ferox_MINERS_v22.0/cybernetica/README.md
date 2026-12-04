# CYBERNETICA — lot 23 (v3.2)

## Périmètre
Régulation physique d'une serre civile idéale, hors ligne. La consigne est un paramètre du modèle, non un critère d'admissibilité des résultats scientifiques. Toutes les trajectoires, même défavorables, sont conservées. Aucune commande matérielle, connexion externe, modification d'un agent ou sélection de conclusions scientifiques n'est implémentée.

## Modèle
C dT/dt = P - G(T-Ta), C en J/K, G en W/K, P en W. Température extérieure et puissance constantes sur chaque intervalle. Transition analytique exacte sous ces hypothèses, intégrale analytique des pertes et contrôle du bilan. Quatre politiques : puissance constante, thermostat à hystérésis, proportionnelle avec précompensation nominale, PI à intégration conditionnelle. Gains illustratifs non optimisés. Les métriques mesurent les écarts aux instants échantillonnés (pas le temps continu dans la bande), la chaleur injectée et les changements de puissance. La chaleur injectée en kWh n'est pas nécessairement la consommation électrique d'un chauffage réel.

## Exécution
Depuis la racine du paquet, avec les dépendances des lots précédents installées :

```sh
python -m cybernetica compare examples/lot23/request.json
python -m cybernetica demo work/cyber23
python -m cybernetica verify work/cyber23/cyber.sqlite3
python -m unittest discover -s tests -p test_cybernetica.py -v
```

Le démonstrateur exige un nouveau répertoire sans base existante. Les quatre branches partagent un état initial. Rejeu vérifié par recalcul ; aucune nouvelle unité logique débitée, mais du CPU est utilisé. Les résidus de suivi hors bande sont enregistrés dans TERRIL. Les budgets du noyau restent nominaux, distincts des joules simulés. Le registre NOMOS historique n'est pas modifié ; l'extension s'intègre à NIDUS par CyberWorld.

## Limites
Paramètres synthétiques, modèle thermique homogène, sans soleil, humidité, bruit de capteur, délais d'actionneur, ni réseau physique. Pas de preuve générale de stabilité, d'identification, de calibration réelle, de commande optimale ou de déploiement. La comparaison est conditionnelle au scénario et aux gains choisis. Le contrôle énergétique est un contrôle de cohérence du modèle analytique ; les tests comparent également trois transitions à une intégration SciPy indépendante. Les 50 configurations aléatoires sont des contrôles de bilan, non des expériences physiques.
