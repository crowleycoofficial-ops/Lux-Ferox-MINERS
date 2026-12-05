# Lot 80 — ISOMORPHIA

Appelle formalis.engine.analyze pour vérifier le RHS canonique -y et les hypothèses déclarées. Trois domaines : température excédentaire (20 K, 1500 s), tension RC (12 V, 10 s), état abstrait (1, 60 s). Le changement de variables y=x/S, tau=t/ts conserve les solutions sous les hypothèses fixes. Quatre contrôles négatifs : quadratic, forced_thermal, invalid_units, unknown_denominator. Aucune preuve générale d’isomorphisme, ni identité physique, ni accès à des données non publiques.

Depuis la racine du paquet :

```sh
python -m calculus_communis.campaign
python -m unittest discover -s tests -p test_common_calculus.py -v
```

`BENCHMARK_OFFLINE.json` : deterministic report / rapport déterministe.
