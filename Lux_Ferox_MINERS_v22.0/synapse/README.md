# SYNAPSE — lot 18 (v2.7)

Interface scientifique locale, sans rendu. Le catalogue expose les cinq modèles NOMOS hérités. Trois protocoles exécutables, limités à des contrastes thermiques civils, comparent orientation du stratifié, épaisseur du panneau ou condition de frontière du tampon thermique-hygrique. Aucun LLM, réseau, matériel ou code arbitraire n'est appelé. Les rôles PROPOSER, CRITIC et RECORDER sont des fonctions déterministes, pas des agents indépendants.

## Reproduction
Depuis la racine, dans l'environnement Python du lot 17 :

```sh
python -m synapse catalog
python -m synapse.demo
python -m synapse --db work/research.db init
python -m synapse plan examples/lot18/request.json > work/plan.json
python -m synapse --db work/research.db run work/plan.json --expected EMPREINTE_RENVOYEE_PAR_INIT
python -m synapse --db work/research.db knowledge
python -m synapse --db work/research.db verify
python -m unittest discover -s tests -p test_synapse.py -v
```

Le plan est enregistré avant l'appel aux solveurs; il peut réutiliser des observations déjà disponibles. Ce n'est donc pas une preuve de préenregistrement aveugle. Une transaction distincte conserve les résultats, puis une autre l'évaluation. Si le budget est insuffisant, le plan peut rester enregistré; après interruption, reprendre avec la tête courante de la branche. Les résultats héritent du cache et du budget par branche de NIDUS, pas d'un budget global. Le registre conserve les références SHA-256, le plan, les observations, la direction et le seuil d'effet minimal. `verify` vérifie les liens et recalcule les verdicts depuis les observations stockées, sans relancer les solveurs.

Le contraste est traitement moins témoin. Un effet orienté >= seuil soutient l'hypothèse dans le modèle; <= -seuil la contredit; entre les deux, l'effet est non concluant. Un contrôle numérique échoué rend l'évaluation non concluante. Le seuil est une convention de test, pas une significativité statistique. Les résultats non concluants ou contradictoires rejoignent TERRIL dans l'état NIDUS. Aucun transfert automatique vers le registre de connaissances STOCKPILE. Aucune découverte physique ni causalité externe n'est revendiquée. Le benchmark réutilise les mêmes observations pour trois hypothèses; celles-ci ne constituent pas trois réplications indépendantes.
