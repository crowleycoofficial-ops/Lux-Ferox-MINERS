# REFINERY — lot 09

Affinage déterministe de `furnace.v1` en `refinery.v1`. La CLI rejoue d'abord le lot 08 à partir de son instantané concentrateur et de ses déclarations d'origine. Le hash n'est pas une signature ni une preuve externe. Les fonctions Python internes supposent des entrées déjà validées.

Neuf profils : matériaux architecturés, métamatériaux mécaniques/acoustiques/photoniques/thermiques, biomimétisme, matériaux hiérarchiques, adaptatifs et circulaires. Chaque profil exige des champs distincts selon sa nature. La fiche biomimétique sépare référence biologique, fonction, mécanisme, transfert en ingénierie, limite d'échelle et comparaison à un témoin. Une fiche complète n'est pas une preuve. Les champs manquants vont au TERRIL. Les catégories ne sont pas exclusives et les profils ne sont pas découverts automatiquement. `CAMPAIGNS.json` donne huit requêtes proposées (non exécutées), avec gisements et miners. Le plan ne modifie pas les 15 skills historiques.

- Polynômes bornés à coefficients rationnels, dimensions SI déclarées dans l'ordre kg, m, s, A, K, mol, cd. Homogénéité de tous les termes non nuls avant annulation et proportionnalité exacte dans une même portée et avec des variables identiques. Ni validation des dimensions déclarées ni solveur général.
- Intervalles normalisés ; pas de propagation statistique ni de covariance. Les bornes déclarées ne sont pas des intervalles de confiance.
- Origines de preuve déclarées, jamais présumées indépendantes. Les candidats restent T0. Qualification T1–T7 par artefacts et tests externes.
- Sorties adressées par contenu ; file SQLite `refinery_outbox` idempotente et distincte de la quarantaine. Consommateur automatique à construire.

## Reproduction

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m refinery run CHEMIN_FURNACE_JSON CHEMIN_CONCENTRATE_JSON --furnace-declarations examples/lot08/declarations.json --declarations examples/lot09/declarations.json --output work/refinery --outbox work/outbox.db
python -m refinery verify CHEMIN_FURNACE_JSON CHEMIN_CONCENTRATE_JSON CHEMIN_REFINERY_JSON --furnace-declarations examples/lot08/declarations.json --declarations examples/lot09/declarations.json
```

Les chemins doivent désigner les instantanés réellement produits avec les exemples du lot 08. Toutes les valeurs des exemples sont fictives. Les modèles et profils doivent être déclarés et reliés à des `record_id` éligibles ; aucun LLM n'est invoqué. Les limites héritées (1000 fiches, validation réseau non réalisée, déploiement non réalisé) restent ouvertes. Simulations multiphysiques et fabricabilité relèvent des futurs ateliers.
