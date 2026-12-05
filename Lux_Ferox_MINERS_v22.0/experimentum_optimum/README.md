# Lot 134 — EXPERIMENTUM OPTIMUM (v14.4)

Énumération de 175 allocations fixes (y compris allocation vide), coût total <=8, coûts (1,1,2,2). Les observations sont conditionnellement indépendantes, sur des unités fraîchement échantillonnées ; les comptes binomiaux suffisent pour ce banc. Probabilités, posteriors et précision MAP moyenne exacts ; entropie numérique. Les optima sont comparés à 1e-12 bit près. La permutation des observations et les compléments binaires expliquent les ex aequo X0/X1. Aucun choix adaptatif ni oracle de lois expérimentales.

À budget 8, huit observations X donnent 0,317056 bit et une précision MAP de 100533/262144 (38,35 %). Six observations X et une Y donnent 0,283478 bit mais 13749/32768 (41,96 %), meilleur MAP du banc. Le protocole équilibré (2,2,1,1) donne 0,242402 bit et 429/1024. Avec coût uniforme, 495 allocations sont comparées ; un optimum informationnel reste constitué de huit X. Le choix du critère modifie donc le protocole. Les coûts sont hypothétiques et les résultats ne se généralisent pas à des dispositifs physiques.

`python -c "from experimentum_optimum.engine import run; print(run())"`. Voir BENCHMARK_OFFLINE.json et examples/lot135/MAP_COMPARISON.json.
