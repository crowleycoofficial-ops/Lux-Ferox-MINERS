# 40 — MORPHOSPATIA (v4.9)

Deux champs abstraits u,v sur un anneau périodique de longueur 2π. Matrice de réaction A = [[1,-2],[2,-3]], diffusion diag(0.05,1) ou diag(0.05,0.05). 24 cellules, RK4, dt=0.02, T=20. Le laplacien centré est diagonal en Fourier; q_k=4 sin²(π k/n)/(2π/n)². La référence est l'exponentielle matricielle de chaque mode du **même modèle semi-discret**. Les huit simulations comparent quatre profils initiaux et deux diffusions. Le mode 4 détecté à 24 cellules nécessite une étude de convergence (lot 42). Pas de saturation dans ce modèle linéaire.

Exécution hors ligne depuis la racine (NumPy, SciPy déjà déclarés dans les dépendances):
```sh
python -m morphospatia examples/lot40/request.json
python -m morphospatia.demo
python -m unittest discover -s tests -p test_spatial_campaign.py -v
```

Les rapports sont conservés dans NIDUS, indexés par empreinte; le rejeu compare les résultats, les réutilisations immédiates vérifient le contenu stocké sans recalcul. Les unités sont adimensionnelles. Aucun accès réseau, raccordement matériel ou validation physique. La reproductibilité numérique inter-plateformes bit à bit n'est pas garantie. Les coûts NIDUS sont des jetons comptables, pas des joules ni des secondes CPU.
