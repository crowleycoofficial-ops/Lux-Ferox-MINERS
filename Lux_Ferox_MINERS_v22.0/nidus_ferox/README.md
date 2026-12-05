# Lot 16 — NIDUS FEROX (v2.5), noyau headless

Noyau expérimental local, sans rendu, sans avatar et sans dépendance à un moteur graphique. Le nom NIDUS FEROX demeure un nom de travail. La source de vérité est un ensemble d'états et objets JSON adressés par SHA-256, enregistrés dans SQLite. Le rendu éventuel sera un consommateur de données, pas le moteur de calcul. Le paquet conserve les lots 01–15.

## Reproduction

Python 3.10+ avec dépendances des lots antérieurs, notamment `requirements.txt` et `virtual_labs/requirements.txt`.

```sh
python -m pip install -r requirements.txt -r virtual_labs/requirements.txt
python -m nidus_ferox.demo --output ./work-lot16
python -m nidus_ferox --db ./work-lot16/nidus.sqlite3 head main
python -m nidus_ferox --db ./work-lot16/nidus.sqlite3 head alternate
python -m nidus_ferox --db ./work-lot16/nidus.sqlite3 verify
python -m unittest discover -s tests -p test_nidus.py -v
```

La démo exige un répertoire sans base NIDUS existante. Pour lancer des expériences séparément, utiliser `python -m nidus_ferox --db world.sqlite3 init`, puis `head main`, `run main <empreinte de tête> examples/lot16/jobs.json --workers 2`. Les commandes `fork`, `inspect`, `catalog`, `import-morphology` et `verify` permettent d'interroger les états, modèles et objets. Les mêmes fonctions sont utilisables directement en Python (`World`), dont `transfer` pour le bilan matière. Aucun appel réseau, LLM, service cloud ou logiciel graphique requis. Le registre ne lance pas de code extrait des documents.

## Modules et frontières

- WORLD / ENTITY : snapshots immuables par contenu, état parent, entités référencées. Import réel du rapport synthétique empaqueté du lot 15, de son maillage et OBJ vérifiés par empreinte. Les 40 génomes et 31 résidus sont accessibles par référence. Le défaut du maillage reste visible ; l'import n'est pas une validation physique.
- NOMOS / AXIOM : catalogue fermé de trois modèles avec unités, limites, hypothèses et coût logique. Thermique 2D (solveur du lot 14), circuit RC paramétré (intégration SciPy), réévaluation des géométries du lot 15. Pas d'interpréteur arbitraire ni de catalogue universel des lois physiques.
- CHRONOS : compteur logique des transitions, branchement à un état ancien, reprise et observation des états conservés. Le temps simulé du RC est exprimé en secondes dans ses paramètres ; le compteur global n'est pas un temps physique synchronisé. Aucun couplage temporel général.
- EXPERIMENT MANAGER : lots de 1 à 16 expériences, jusqu'à quatre threads, contrôles d'entrée, commit atomique avec comparaison de tête. Une branche modifiée entre début et fin invalide le commit ; le calcul déjà effectué n'est pas récupéré. Les expériences identiques sont mises en cache par requête dans une branche, y compris les échecs (pas de politique de retry ni de migration de cache entre versions du modèle). Les fils partagent la mémoire ; ce ne sont pas des processus isolés. Pas de garantie d'accélération, ni de service de planification permanent.
- OIKOS : unités de coût forfaitaires (ni joules, ni euros), budget hérité par branche ; les budgets des branches ne sont pas globalement mutualisés. Bilan matière synthétique par transferts d'entiers en grammes avec conservation exacte. Aucun modèle réel d'énergie ou de fabrication.
- VERITAS : comparaison à une référence analytique ou rejeu géométrique. Les résultats restent `physical_validation=false`. Aucune calibration sur mesures physiques, propagation statistique générale ou preuve de fidélité au réel.
- TERRIL : conservation des résidus importés et des échecs d'exécution ou divergences. La réévaluation utilise toutes les lignées du lot 15, pas seulement celles initialement sélectionnées. Pas de réinjection automatique dans STOCKPILE ni de raccordement unifié à toutes les files historiques.
- SYNAPSE / SCALA / NEXUS / ECOGENESIS : à construire. Aucun agent LLM actif, couplage multiéchelle ou multiphysique, environnement écologique dynamique ni simulateur physique universel. Pas de rendu, connexion robotique, déploiement ou validation réseau.

## Intégrité et données

`verify` contrôle les empreintes des objets présents, leur sérialisation canonique selon le registre existant, les liens d'état, les références et les invariants de base. Ce n'est pas une preuve d'authenticité, un journal signé ou une protection contre un administrateur qui réécrit toute la base. Les états complets sont copiés à chaque transition : stockage et indexation à industrialiser. Les artefacts sont bornés à 16 Mio par objet. Le benchmark contient des durées observées localement, pas une mesure de performance industrielle. Les anciennes archives sont intactes ; le manifeste SHA-256 exclut sa propre entrée, vérifiable séparément. Aucune promotion de maturité scientifique.
