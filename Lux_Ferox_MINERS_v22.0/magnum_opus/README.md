# MAGNUM OPUS — lot 210 — guide général d'exploitation

## Démarrage hors ligne
Décompresser l'archive dans un dossier de travail. Utiliser Python 3.10+ sur Linux avec un environnement virtuel et un stockage persistant. Les tests de livraison utilisent la version et les dépendances indiquées dans `examples/lot210/REPORT_OFFLINE.json`. Pour les moteurs historiques, consulter les exigences optionnelles des guides concernés.

```sh
python -m venv ../miners-venv
source ../miners-venv/bin/activate
python -m pip install -r requirements.txt -r virtual_labs/requirements.txt
python -m magnum_opus audit
python -m magnum_opus replay
python -m unittest discover -s tests -v
```

Créer l'environnement virtuel hors de la distribution auditable, par exemple `python -m venv ../miners-venv` puis `source ../miners-venv/bin/activate`. Les bases de données, journaux de travail, téléchargements et productions doivent également rester hors de l'arbre audité. Les commandes de démonstration n'exigent pas de réseau. Les fonctionnalités PDF de `industrial_mining` nécessitent en plus ses dépendances et la vérification des conditions de licence.

## NIDUS FEROX
```sh
python -m magnum_opus demo ../magnum-demo.db
python -m magnum_opus verify ../magnum-demo.db
python -m magnum_opus resume ../magnum-demo.db
```
La démo exige un chemin de base inexistant, reconstruit la chaîne historique d'ACTUM jusqu'au lot 177, puis enregistre les 36 benchmarks. `resume` est destiné à une base existante contenant un état 177 valide (ou déjà 208). Il ne migre pas automatiquement un état antérieur. L'option `--structural-only` ne remplace pas le rejeu sémantique historique. Une base de production nécessite sauvegardes, contrôle des accès et vérification après restauration.

## Du gisement au savoir
Commencer par `mining/README.md`, `deep_mining/README.md`, `industrial_mining/README.md`. Les commandes `sources`, `add`, `tick`, `verify` sont propres au moteur minier et décrites dans ses guides. Les collecteurs réels nécessitent connectivité, licences et paramètres valides. Aucune tâche réseau ou périodique n'est activée par MAGNUM OPUS. Les 15 skills restent des instructions à exploiter séparément, non des agents déjà installés. Les notices ne sont pas des preuves scientifiques; utiliser `shared/PROTOCOL.md`, `shared/DISPATCH.md` et `registry.py` pour les affirmations atomiques vérifiées, avec provenance et statut.

## Du savoir à l'objet
`inventio_scientifica` → `circuitus_epistemicus` → `autonomia_scientifica` relie des modèles et expériences synthétiques aux plans de fabrication. `fabricatio_integrata`, `synchronia_fabrilis` et `metabolismus_industrialis` gèrent des modèles de production et ressources. Les références aux lots 189, 195, 204 sont effectivement appelées dans le moteur 207. Le banc reste un catalogue civil fermé; pas de générateur universel d'hypothèses ni de commande de machines. Les plans sont candidats et nécessitent une qualification indépendante; les données externes non vérifiées restent non vérifiées. TERRIL conserve les résidus sans leur attribuer une valeur fictive.

## Critères de passage à l'exploitation
1. Rejouer les tests et contrôler les empreintes sur la cible réelle.
2. Configurer un stockage persistant, les sauvegardes et les accès. Vérifier les collecteurs et licences sur un petit échantillon.
3. Choisir un problème scientifique borné et un banc physique civil instrumenté; documenter les mesures indépendantes et les incertitudes.
4. Ne connecter des équipements qu'après validation des interfaces, qualifications et protections propres aux installations.
5. Enregistrer les échecs et les limites dans TERRIL et ne promouvoir que les résultats justifiés.

## Limites de clôture
La version 22.0 achève le plan de 210 lots, non une qualification industrielle. Elle ne contient pas une AGI autonome, une installation cloud, une certification, une commande matérielle générale ou un service exécuté en permanence. Les preuves exactes et les blocages de livraison sont dans `examples/lot210/`. Les modules hérités restent inchangés hors README et manifeste principal.
