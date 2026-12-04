# SCALABILITAS — lot 159 / v16.9

Neuf scénarios annuels fixes : trois lignes fictives, trois couples (démarrages prévus, demande). Les démarrages sont plafonnés par la capacité ; les ventes par les unités acceptées et la demande. Les coûts fixes annuels et variables par démarrage sont nominaux. Prix de vente hypothétique 24 EUR. Toute production est chargée en coût, y compris les invendus, sans crédit de stock ni valorisation des résidus. Résultat = recettes moins charges modélisées, pas bénéfice net. Pas de financement, fiscalité, amortissement, prévision de demande ou investissement recommandé. Ce banc annuel ne prolonge pas numériquement les stocks du scénario logistique de quatre semaines ; il réutilise le même bilan de fabrication.

`BENCHMARK_OFFLINE.json`

```sh
python -m unittest discover -s tests -p test_industrialisatio159_campaign.py -v
```
