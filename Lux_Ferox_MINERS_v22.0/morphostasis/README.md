# 41 — MORPHOSTASIS (v5.0)

Le lot 40 détecte une croissance linéaire non bornée par le modèle; le lot 41 ajoute uniquement le terme mathématique -u³ au premier champ. À T=40, le banc compare six profils non linéaires, le contrôle mixte linéaire et le contrôle mixte à diffusion égale. Modes 2 et 3 approchent des états stationnaires sur l'horizon étudié; le profil mixte évolue encore. La translation de quatre cellules (sur 24) donne la même trajectoire finale après translation inverse. Le mode 4, beaucoup plus faible, motive le lot 42. Le champ dominant est un argmax numérique, non une preuve de motif si l'amplitude est négligeable. Pas de preuve générale de stabilité ni de modèle chimique ou biologique.

Exécution hors ligne depuis la racine (NumPy, SciPy déjà déclarés dans les dépendances):
```sh
python -m morphostasis examples/lot41/request.json
python -m morphostasis.demo
python -m unittest discover -s tests -p test_spatial_campaign.py -v
```

Les rapports sont conservés dans NIDUS, indexés par empreinte; le rejeu compare les résultats, les réutilisations immédiates vérifient le contenu stocké sans recalcul. Les unités sont adimensionnelles. Aucun accès réseau, raccordement matériel ou validation physique. La reproductibilité numérique inter-plateformes bit à bit n'est pas garantie. Les coûts NIDUS sont des jetons comptables, pas des joules ni des secondes CPU.
