# RETICULUM — Lot 30, v3.9

Banc hors ligne de comptabilité thermique civile, sans pilotage d'équipements. Deux services (chaleur auxiliaire du tri papier/verre de MATERIA PRIMA et second besoin fictif d'un bâtiment) sur deux fenêtres horaires. La source est le flux calculé par SYMBIOSIS à partir de CYBERNETICA. COMPUTATIO mutualise le rapport thermique. Le rapport SYMBIOSIS de référence doit être indépendant (`baseline`) ; son électricité auxiliaire est remplacée, et non ajoutée, dans le bilan RETICULUM.

## Reproduction

Depuis la racine du paquet, avec les dépendances des lots précédents installées :

```sh
python -m reticulum run examples/lot30/request.json --cache /tmp/reticulum-cache.sqlite3
python -m reticulum demo /tmp/reticulum-demo-neuf
python -m reticulum verify /tmp/reticulum-demo-neuf/reticulum.sqlite3
python -m unittest discover -s tests -p test_reticulum.py -v
sha256sum -c SHA256SUMS.txt
```

Utiliser un dossier neuf pour `demo`. Les trois topologies prédéfinies sont `isolated`, `direct`, `buffered` ; les trois scénarios sont `normal`, `buffer_outage`, `limited_backup`. Aucune génération automatique de topologies. Le démonstrateur crée neuf branches ; les neuf rapports sont vérifiés par rejeu. Les reçus d'exécution sont séparés des résultats scientifiques. Les comparaisons de Pareto sont descriptives sur ces trois variantes, pour trois critères à minimiser (électricité auxiliaire, demande non satisfaite, capacité nominale du stockage), et non une optimisation générale.

## Contrat et limites

`reticulum.report.v1` contient les empreintes des objets amont, les flux dirigés en J entiers, les demandes, les flux directs, décharges, appoint électrique, demande non satisfaite, stockage et bilans par nœud et par fenêtre. Le bilan thermique élargi inclut la variation d'énergie interne de la serre et les échanges restants ; il ne comprend pas la dissipation de l'électricité du tri. Les flux vers l'ambiance ne constituent pas des stocks récupérables. Les résidus sont référencés dans NIDUS ; aucun raccordement automatique au TERRIL historique. Les observations informationnelles sont celles du rapport physique partagé.

La capacité et les pertes du stockage et du transfert sont des coefficients synthétiques fixes ; le second besoin est fictif. Le stockage est supposé isotherme à la température du service A ; le service B est à 280 K et la température de A est au moins 280 K. La disponibilité intra-fenêtre est idéalisée, avec ordre de service fixe A puis B. La panne du stockage empêche charge/décharge durant la seconde fenêtre, sans disparition du stock ; les pertes continuent. L'appoint résistif est idéal, plafonné par la limite déclarée (et à 10 kJ/fenêtre dans le scénario limité). Le plafond global signale une insuffisance sans résoudre une allocation électrique dynamique. Les plans matériels sont des prévisions, pas des transformations effectivement réalisées. Les bilans exacts ne prouvent pas la faisabilité d'un échangeur, du stockage ou d'un équipement réel. Aucun modèle de pression, débit, transfert de masse, pompe, rétroaction sur la serre, validation physique ou déploiement. Aucun LLM ni action externe.
