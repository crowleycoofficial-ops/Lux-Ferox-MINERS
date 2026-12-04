# EGO SCIENTIFICUM — lot 139

Révision des croyances sur huit régimes binaires fixes. STATIC utilise le rapport de vraisemblance 3 ou 1/3, ANCHOR_LOW initialise P(haut)=1/10. ASYM_LOW remplace le rapport 1/3 par 1/9, ASYM_HIGH remplace 3 par 9. Les poids des trajectoires sont indépendants du profil : chaque observation concorde avec l’état latent avec probabilité 3/4. Les égalités à 1/2 valent une demi-décision correcte. 8 × 4 × 256 évaluations exactes. Les contrôles miroir inversent les labels. Aucun paramètre n’est calibré sur des personnes.

## Reproduction

```sh
python -m unittest discover -s tests -p test_plasticitas141_campaign.py -v
python -m plasticitas_epistemica.campaign
```

`BENCHMARK_OFFLINE.json` : exact rational results.

See / voir `examples/lot138/NEUROSCIENCE_METASCIENCE.md` for bibliographic motivation and limitations.
