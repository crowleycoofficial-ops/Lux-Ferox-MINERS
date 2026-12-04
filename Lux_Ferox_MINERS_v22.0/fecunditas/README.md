# FECUNDITAS — lot 117

Mesure le nombre d’hypothèses distinctes réfutées, le nombre de paires discriminées, le premier essai couvrant les trois réfutations et le crédit de première réfutation par profil. Ce crédit dépend de l’ordre, pas d’une causalité démontrée. Le ratio réfutations distinctes/essai est nominal, non un coût CPU. Les budgets imbriqués et les graines répétées ne sont pas indépendants. À huit essais, MAD SCIENTIST couvre les trois réfutations dans 48/48 panels, CONTRAST 40/48 et POLYPHONIA 27/48. À seize, les trois atteignent 48/48. Ce banc ne mesure ni les effets historiques de la guerre ni la productivité scientifique générale. Aucun LLM, réseau, matériel ou exécution autonome nouvelle.

Depuis la racine :

```sh
python -m fecunditas.campaign
python -m unittest discover -s tests -p test_polyphonia117_campaign.py -v
```

`BENCHMARK_OFFLINE.json` — deterministic report.
