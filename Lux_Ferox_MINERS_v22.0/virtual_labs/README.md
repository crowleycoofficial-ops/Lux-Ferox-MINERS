# Lot 14 — VIRTUAL LABORATORIES (v2.3)

Prototype hors ligne. Les dossiers de la forge, le stock et le rapport des ateliers sont rejoués avant calcul. Le lot 14 ne modifie aucun moteur des lots 01–13. Il produit des résultats adressés par SHA-256, un registre SQLite de reçus et une file locale de résidus, sans promotion de maturité scientifique. Les calculs synthétiques indépendants sont séparés des expériences reliées aux panneaux.

## Installation et reproduction

Depuis la racine du paquet, dans un environnement Python 3.10+ avec dépendances compatibles :

```sh
python -m pip install -r requirements.txt -r virtual_labs/requirements.txt
python -m virtual_labs.demo --output lab-run
python -m unittest discover -s tests -p test_virtual_labs.py -v
```

Pour la suite cumulative, installer aussi les dépendances des lots antérieurs selon leurs guides. Les tests réseau précédents restent simulés. Le démonstrateur crée ses propres entrées synthétiques. Pour des dossiers préexistants, `python -m virtual_labs --help` indique les chemins requis (stock, identifiant d'instantané, demande, rapport forge, outbox, rapport atelier, sortie, registre). Utiliser un espace de stockage persistant ; aucune API distante, aucune clé ni aucun coût cloud requis.

## Modèles et critères

- THERMAL/MATERIAL : volumes finis 2D, conduction stationnaire scalaire isotrope, contact parfait, faces à température imposée et côtés adiabatiques, épaisseur hors plan unitaire. Résistances de demi-cellules en série. Les interfaces sont alignées sur le maillage. Deux résolutions (8 puis 16 cellules par phase sur l'axe de partition) et deux bornes de conductivité sont calculées pour chaque panneau. Comparaison au modèle 1D et bilan des flux, tolérance relative/absolue 1e-8 dans les unités du modèle. La concordance ne prouve pas une convergence générale ni la fidélité à un matériau réel.
- MECHANICAL : treillis linéaire à deux barres, déplacements et équilibre des forces, référence analytique ; aucun calcul structurel des panneaux.
- ELECTRONIC : circuit RC idéal 1 V, intégration scipy et comparaison exponentielle. Aucun simulateur SPICE installé ou exécuté.
- ROBOTICS : cinématique directe d'un bras planaire éducatif et comparaison du jacobien par différences finies. Pas de dynamique, collision, commande ou matériel.
- MORPHOGENESIS/META : isosurface gyroïde échantillonnée 32³, marching cubes ; maillage ouvert sans épaisseur, sans propriétés effectives. Fichier OBJ dérivé de la géométrie JSON. Aucun calcul de dispersion ni homogénéisation mécanique des métamatériaux.
- DIGITAL TWIN : manifeste statique des géométries, dimensions, références CAO et expériences. Pas de rendu interactif, de connexion SCORDALUS ou de synchronisation physique.
- EVOLUTION : non implémenté. BIOSYNTHESIS reste à équiper. Aucun transfert biologique validé.

## Données et limites

`BENCHMARK_OFFLINE.json` contient les résultats réellement calculés ; `examples/lot14/` conserve le maillage et la scène du banc synthétique. Le format `virtual.labs.v1` référence les sources et enregistre l'environnement numérique. La reproductibilité octet à octet est testée dans le même environnement seulement ; les versions de bibliothèques et les architectures peuvent changer les arrondis. `virtual_ledger` conserve les résultats et les résidus de façon idempotente ; le consommateur TERRIL historique n'est pas raccordé. Les contrôles d'intégrité ne constituent pas une signature ni une validation physique. Les erreurs numériques non conformes sont conservées ; les erreurs d'entrée bloquent l'exécution. Aucun déploiement, service externe, solveur SPICE, moteur robotique, ou optimisation évolutionnaire n'est revendiqué.
