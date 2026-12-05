# QUORUM DYNAMICA — lot 72 / v8.1 (FR)

Onze événements scénarisés sur un modèle thermique passif à deux cellules : ajout, révision, retrait. Calcul exact des ensembles compatibles et journal chaîné par SHA-256. Une révision produit une solution unique fausse, puis une observation complémentaire révèle une contradiction. Une correction restaure la vérité synthétique, tandis qu’une borne élargie réouvre l’ambiguïté. Les coûts actifs ne sont pas des coûts cumulés. Aucun diagnostic causal de capteur, acquisition externe, ni agent autonome. Le journal est contrôlé par rejeu dans NIDUS, sans signature d’auteur.

```sh
python -m quorum_dynamica.campaign
python -m unittest discover -s tests -p test_quorum_dynamics.py -v
```

Benchmark: `BENCHMARK_OFFLINE.json`.
