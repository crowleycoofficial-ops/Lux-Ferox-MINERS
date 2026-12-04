# SYMBIOSIS — lot 29 / v3.8

## Objet
Démonstrateur hors ligne de cascade thermique civile. Une fraction déclarée des échanges thermiques sortants de la serre idéalisée CYBERNETICA est offerte au service thermique auxiliaire fictif de MATERIA PRIMA via ENERGIA. ORGANUM assemble les bilans et INFORMATIO encode les mêmes observations. COMPUTATIO mutualise le calcul physique. NIDUS conserve les branches et les résidus.

## Exécution
Depuis la racine du paquet (Python et dépendances historiques) :

```sh
python -m symbiosis run examples/lot29/request.json --cache ./sym-cache.db
python -m symbiosis demo ./sym-demo
python -m symbiosis verify ./sym-demo/symbiosis.sqlite3
python -m unittest discover -s tests -p test_symbiosis.py -v
sha256sum -c SHA256SUMS.txt
```
Utiliser un dossier de démonstration neuf. Les commandes sont locales, sans service ni matériel externe. `BENCHMARK_OFFLINE.json` contient les cinq variantes, leurs reçus et leur vérification.

## Contrat et modèle
`request.json` contient `organum` (contrat existant) et `collection_permille` (deux valeurs entières de 0 à 1000). Les sources thermiques du modèle matériel doivent être `[0,0]` avant dérivation. Les deux intervalles de MATERIA doivent couvrir exactement l'horizon CYBERNETICA et chacun doit être un multiple entier du pas thermique. Le port transporte des joules à température déclarée. Seuls les échanges positifs dont la température de collecte est comprise entre la température extérieure et les deux températures intérieures de début/fin sont éligibles. La fraction offerte est arrondie vers le bas en joules. Les sources sont identiques dans les trois variantes de comparaison ; ENERGIA décide de leur utilisation selon sa politique. La référence sans collecte est aussi conservée.

Le bilan thermique commun est :

`chauffage serre + électricité auxiliaire = variation d'énergie interne serre + échange net serre non offert + chaleur auxiliaire délivrée + rejet + perte stockage + stock final`.

Le bilan du port ENERGIA est entier exact ; celui de la serre et du système couplé est en virgule flottante. L'électricité du tri est incluse dans l'électricité totale mais pas dans ce bilan thermique : sa dissipation n'est pas modélisée. Les apports de l'environnement restent signés. Les résidus sont des références, non des stocks supplémentaires. Le rapport `symbiosis.report.v1` référence les rapports des moteurs par SHA-256, ainsi que l'assemblage ORGANUM. Le rejeu complet recalcule la thermique une fois par configuration distincte, puis les rapports dérivés.

## Résultats de référence
Deux heures, 120 pas de 60 s ; collecte offerte 92 160 J sur la première heure, nulle sur la seconde ; besoin auxiliaire 40 000 J puis 8 960 J. Électricité auxiliaire : 48 960 J (baseline), 8 960 J (direct), 0 J (storage). Dans le dernier cas : rejet 32 160 J, perte de stockage 400 J, stock final 10 640 J. Écart thermique global absolu 9,32e-10 J environ. Les cinq branches partagent un calcul de production ; la vérification en effectue un autre. Le scénario sous budget conserve le déficit et ne prétend pas avoir exécuté le procédé.

## Limites
Modèle synthétique sans validation physique. La collecte est une hypothèse de disponibilité, pas une efficacité d'échangeur calculée. L'échange de la serre est supposé inchangé : aucune rétroaction thermique ni modification des conditions de bord. Les disponibilités sont agrégées par fenêtre avec disponibilité intra-fenêtre idéalisée. Le service auxiliaire à 283 K est une abstraction basse température, pas une spécification de tri industriel. Pas de dimensionnement, débit, transfert de masse, auxiliaires électriques de collecte ni réseau général multiports. Le gain est donc conditionnel, pas une prévision d'économie réelle. Pas de bilan exergétique global. Le plafond électrique signale l'insuffisance sans ordonnancement réel. Cache local, aucun déploiement. TERRIL conserve les références sans réinjection automatique dans les stocks historiques.
