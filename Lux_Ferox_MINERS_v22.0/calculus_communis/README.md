# Lot 81 — CALCULUS COMMUNIS

54 demandes : trois domaines × deux méthodes × trois pas × trois horizons. Les trois modes restituent exactement les mêmes valeurs et unités, vérifiées par intégration directe en coordonnées physiques (étages RK4 indépendants). Mises à jour : 1008/336/192 ; valeurs stockées dans le cache : 0/18/198. Ce dernier compteur ne mesure pas les octets. TIMING.json : sept séries alternées de douze lots, CPU et temps mural, clés préconstruites, cache froid à chaque lot, allocation et restitution comprises. Le calcul du registre FORMALIS, la génération des clés et les E/S sont exclus. Comparaison avec récurrence répétée, pas avec exponentiation directe ou solution analytique. Les mesures dépendent de la machine, aucun gain énergétique n’est mesuré. Les résultats exacts sont ceux de la discrétisation, pas du modèle continu. Le rapport déterministe exclut le chronométrage et inclut les limites dans TERRIL. NIDUS conserve le rapport, pas le cache lui-même.

Depuis la racine du paquet :

```sh
python -m calculus_communis.campaign
python -m unittest discover -s tests -p test_common_calculus.py -v
```

`BENCHMARK_OFFLINE.json` : deterministic report / rapport déterministe.
