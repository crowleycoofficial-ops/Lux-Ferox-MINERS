# COMPUTATIO — lot 27 (v3.6)

Banc hors ligne limité aux observations thermiques civiles de CYBERNETICA. Compare les appels séquentiels, les threads, le cache froid et le cache chaud. Le cache conserve les rapports complets, indexés par SHA-256 du modèle, des paramètres validés et d'une empreinte de l'implémentation et du runtime. La déduplication est exacte et interne à un lot, pas une approximation numérique. Les résultats restent dans l'ordre des demandes et sont comparés par empreinte. Les résultats dont le contrôle numérique échoue ne sont pas mis en cache. Une divergence d'intégrité bloque le rejeu ; le cache n'est ni signé ni une preuve contre un adversaire capable de réécrire données et empreintes.

```sh
python -m computatio examples/lot27/request.json --mode sequential
python -m computatio examples/lot27/request.json --mode cached_threads --cache ./thermal-cache.db
# Relancer la commande précédente : cache chaud.
python -m computatio examples/lot27/request.json --benchmark
python -m unittest discover -s tests -p test_computatio.py -v
```

Banc : 24 demandes, 8 paramètres distincts, 180 pas par calcul. Cinq répétitions indépendantes par stratégie ; médianes de temps mural et CPU du processus, y compris les opérations de cache et de hachage mais hors création initiale du cache. Les allocations Python sont mesurées lors de passages distincts avec tracemalloc (pas la RSS, ni la mémoire native ou GPU). Le résultat CLI comporte les empreintes des rapports ; les rapports complets sont conservés dans SQLite en mode cache. Aucun joule ni coût monétaire n'est mesuré. Les résultats ne sont pas extrapolables à des solveurs lourds. Les threads Python ne garantissent pas une accélération. Le benchmark contient une empreinte de l'environnement et ne promet pas une identité binaire interplateforme.

Limites : 64 demandes, 4 threads, 4096 entrées ; pas d'éviction automatique ni quota en octets. Pas de réservation interprocessus : deux lots simultanés peuvent recalculer une même tâche. Empreinte conservatrice mais pas fermeture exhaustive des dépendances ni de l'environnement. Aucun raccordement automatique aux autres modules, à NIDUS, au TERRIL historique ou aux LLM ; aucun réseau, déploiement ou matériel. Ce lot ne modifie aucun résultat scientifique ni ne supprime les expériences distinctes. Les entrées invalides et échecs sont remontés au demandeur, pas archivés automatiquement.
