# MULTISCALA — lot 32 (v4.1)

Laboratoire hors ligne de réduction d'échelle du modèle thermique passif de MORPHODYNAMICA. Les termes micro/méso/macro désignent ici exclusivement 9, 3 et 1 cellules ou groupes numériques, pas des échelles atomiques réelles.

## Exécution

Depuis la racine du paquet, avec les dépendances existantes :

```sh
python -m multiscala examples/lot32/request.json
python -m multiscala.demo
python -m unittest discover -s tests -p test_multiscala.py -v
```

## Modèle

Chaque cellule a C=1 J/K et chaque arête G=1/8 W/K; le pas vaut 1 s. Les groupes sont des singletons, trois triplets contigus ou un groupe unique. La capacité d'un groupe est sa taille; la conductance intergroupe est la somme des conductances traversant sa frontière. La mise à jour des moyennes suppose une température uniforme à l'intérieur de chaque groupe. L'opérateur rationnel est convexe et conserve la somme pondérée des températures excédentaires. Le test structurel de fermeture exacte compare, pour chaque cellule d'un groupe, le nombre de connexions vers chaque autre groupe. S'il passe, la moyenne de groupe est exactement reproduite pour tout état initial du modèle linéaire considéré. La reconstruction locale constante peut néanmoins être erronée.

## Vérification

Le moteur appelle réellement MORPHODYNAMICA et conserve son rapport complet avec son SHA-256. Les erreurs maximales des moyennes et des cellules reconstruites sont mesurées sur les 33 états, y compris t=0. Les fractions sont encodées comme deux chaînes [numérateur, dénominateur]. Le seuil local illustratif de 0,1 K n'est pas une spécification industrielle. Le TERRIL NIDUS conserve les échecs de fermeture et de tolérance; les détails sont aussi présents dans la référence fine. Le démonstrateur crée 24 branches (4 topologies, 2 états initiaux, 3 échelles), vérifie les rapports par rejeu et ne déploie rien.

## Limites

Les tailles 9, 3, 1 ne sont pas un benchmark de vitesse. Les termes d'une multiplication matricielle dense sont 81, 9 et 1; ces comptes ne mesurent ni le temps CPU ni l'énergie. La référence détaillée est recalculée par configuration et conservée intégralement, donc le banc n'économise pas encore effectivement le coût global ni l'espace disque. Les coûts NIDUS de 32 unités sont nominaux. Le rejeu réutilise le rapport persistant mais le recalcule pour vérifier son intégrité. Pas de modèle atomistique, homogénéisation 3D de matériaux, renormalisation physique générale, sélection adaptative d'échelle, couplage industriel ou validation physique. Les paramètres et partitions sont fixes.
