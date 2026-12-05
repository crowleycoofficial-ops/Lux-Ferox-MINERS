# AUDITIO UNIVERSALIS — lot 209

Audit local du manifeste : doublons, chemins invalides, fichiers absents ou supplémentaires, empreintes différentes. Les fichiers compilés Python (`__pycache__`, `.pyc`) sont exclus. Le manifeste ne s'inclut pas lui-même. Une empreinte cohérente ne garantit pas la provenance ou l'authenticité d'une distribution.

```sh
python -m magnum_opus audit
python -m unittest discover -s tests -v
```

Les résultats effectivement obtenus lors de la livraison figurent dans `examples/lot210/`. Ne pas confondre tests non exécutés, tests interrompus et tests réussis. Lancer les tests sur une copie de travail, les données persistantes à l'extérieur de la distribution. Les suites historiques peuvent utiliser des dépendances optionnelles et durer plusieurs minutes.
