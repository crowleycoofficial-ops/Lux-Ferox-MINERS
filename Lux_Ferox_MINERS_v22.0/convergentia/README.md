# CONVERGENTIA — lot 58 / v6.7

Banc mathématique fini de rectangles décoratifs adimensionnels, à aire entière fixée. Deux méthodes déterministes, sans échange de résultats intermédiaires : énumération de toutes les paires ordonnées de côtés entiers entre 1 et A, puis recherche des diviseurs jusqu'à la racine entière de A. La seconde méthode sélectionne le diviseur le plus proche de la racine. En effet, sur 0 < w ≤ √A, w+A/w décroît. Le périmètre est 2(w+h). Les six résultats concordent exactement.

Les compteurs mesurent les paires testées et les diviseurs testés, pas des opérations CPU équivalentes. Le banc n'est pas une simulation de populations ou de processus d'invention. Aucun résultat historique ou matériel n'est validé. Le domaine est fermé à six aires. Voir `BENCHMARK_OFFLINE.json` et `../cognitio_geometrica/campaign.py`.
