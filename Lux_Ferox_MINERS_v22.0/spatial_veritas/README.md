# 42 — SPATIAL VERITAS (v5.1)

Les lots 40 et 41 détectent le mode 4 sur 24 cellules. Le lot 42 compare les spectres sur 24, 48, 96 cellules et le spectre continu (q_k=k²). La croissance linéaire du mode 4 change de signe: +0.04365, +0.00353, -0.00706, -0.01064. Le mode 4 est donc une instabilité linéaire induite par le maillage grossier pour ce modèle. Les modes 2 et 3 restent instables dans le modèle continu. Huit simulations non linéaires comparent deux profils (mode 2, mode 4), deux grilles (24,48) et deux pas par grille. La différence spatiale est mesurée sur les nœuds communs, pas une borne d'erreur continue. La grille 96 n'est utilisée que pour le spectre. Les écarts finaux temporels proches de l'arrondi ne démontrent pas un ordre de convergence global. La stabilité linéaire d'un mode ne prouve pas la stabilité non linéaire globale.

Exécution hors ligne depuis la racine (NumPy, SciPy déjà déclarés dans les dépendances):
```sh
python -m spatial_veritas examples/lot42/request.json
python -m spatial_veritas.demo
python -m unittest discover -s tests -p test_spatial_campaign.py -v
```

Les rapports sont conservés dans NIDUS, indexés par empreinte; le rejeu compare les résultats, les réutilisations immédiates vérifient le contenu stocké sans recalcul. Les unités sont adimensionnelles. Aucun accès réseau, raccordement matériel ou validation physique. La reproductibilité numérique inter-plateformes bit à bit n'est pas garantie. Les coûts NIDUS sont des jetons comptables, pas des joules ni des secondes CPU.
