# CATENA INDUSTRIALIS — lot 157 / v16.7

Simulation fixe sur quatre semaines : demande 100 ébauches/semaine, stock initial 50, deux routes fictives (100/0 et 60/40). Trois scénarios : nominal, panne principale semaines 2 et 3, panne commune semaines 2 et 3. Les commandes non servies sont reportées ; les réceptions perdues ne sont pas rattrapées. Prix nominaux 8/9 EUR par ébauche de 5 kg. Le coût concerne les réceptions, pas le stock initial ni les pénuries. Aucun fournisseur réel, ordre, délai externe, optimisation d’acquisition ou achat. Résultats : 400/400 en nominal, 250/330 unités en panne principale, 250/250 en panne commune. Le bilan stock et demande est contrôlé à chaque période.

`BENCHMARK_OFFLINE.json`

```sh
python -m unittest discover -s tests -p test_industrialisatio159_campaign.py -v
```
