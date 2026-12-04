# Lot 15 — MORPHOGENESIS & EVOLUTION

Prototype de recherche géométrique civil, hors ligne, Python 3.10+ avec les dépendances de `virtual_labs/requirements.txt`. Le démonstrateur rejoue le lot 14, vérifie son instantané et lance une expérience synthétique indépendante. Il n'exécute aucun code issu des documents miniers.

```sh
python -m pip install -r requirements.txt -r virtual_labs/requirements.txt
python -m morphogenesis.demo --output ./work-lot15
python -m unittest discover -s tests -p test_morphogenesis.py -v
sha256sum -c SHA256SUMS.txt
```

## Moteur
- Cinq générateurs : approximations trigonométriques gyroïde, Schwarz P et D ; parois de Voronoï périodique ; motif Gray–Scott 2D extrudé. Le terme hiérarchique superpose une seconde fréquence spatiale : il ne constitue pas un modèle multiéchelle homogénéisé.
- Génomes versionnés par empreinte, parentés, graines pseudo-aléatoires, mutations et recombinaison de paramètres. Deux nouveaux individus par génération après initialisation. Population de 5 à 24, 1 à 10 générations, grille cubique 16 à 48 pour la recherche.
- Sélection Pareto : minimiser l'écart de porosité à la cible, la fraction de solide hors de la plus grande composante et la fraction de vide hors de la plus grande composante. Connectivité à six voisins non périodique. Les égalités et compromis restent visibles. Le classement final par somme des objectifs est un choix de démonstration, non une règle universelle.
- Archive de tous les génomes, mesures, identifiants parentaux et empreintes de masques. `engine.regrade(report_path, target)` rejoue les géométries, vérifie les empreintes et recalcule le front pour une nouvelle cible de porosité. Le rapport d'origine reste intact.
- Export JSON/OBJ du candidat sélectionné, maillage par Marching Cubes d'un masque voxelisé avec bordure vide. Le contrôle des incidences d'arêtes échoue sur le candidat du banc : résultat préservé et signalé au TERRIL, **non fabricable en l'état**. Pas de garantie de topologie, précision dimensionnelle ou conformité.

## Portée
Le rapport `morphogenesis.v1` référence l'instantané du lot 14 vérifié par contenu, sans prétendre hériter de ses propriétés physiques. Il n'y a pas de validation physique, ni d'optimisation de résistance, de conductivité, d'acoustique ou de photonicité. La surface d'interface est un proxy voxelisé, pas une surface physique exacte. Les noms TPMS désignent des approximations, pas des surfaces minimales rigoureuses. Gray–Scott est un motif mathématique non biologique. Le biomimétisme reste une piste de transfert à valider. Pas d'optimisation topologique par éléments finis ni de couplage multiphysique. Le consommateur du TERRIL historique et le déploiement restent ouverts.

`BENCHMARK_OFFLINE.json` contient les résultats mesurés. `examples/lot15/` contient le rapport complet adressé par SHA-256 et les exports géométriques. Le registre SQLite reçoit les candidats et les résidus ; le rejeu identique est idempotent dans le même environnement logiciel. Aucun accès réseau, coût cloud ni installation de skill.
