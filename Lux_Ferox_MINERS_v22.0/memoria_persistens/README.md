# 79 bis — MEMORIA PERSISTENS (v9.1)

ACTUM est un point de reprise immuable adressé par SHA-256 dans NIDUS, pour deux récurrences rationnelles fixes (Euler et RK4, h=1/16, y'=-y, y(0)=1). Les étapes 0, 8, 16 et 32 portent méthode, version, hypothèses, résultat, dépendance et statut. Les deux étapes finales sont complètes pour cet horizon uniquement. Le rejet de la correspondance quadratique est aussi conservé.

`python -m calculus_veritas.campaign` crée un monde temporaire, enregistre les pas 0 et 8, ouvre une branche historique, rouvre SQLite et prolonge main jusqu'à 32. 16 puis 48 mises à jour, répétition 0; les vérifications sont distinctes et ne sont pas incluses dans ce compteur. L'échantillon `examples/lot81bis/WORLD.sqlite3` peut être consulté avec `ActumWorld(path).catalogue()` ou `.catalogue('checkpoint8')` et `.verify_actum()`.

Les transactions et références sont locales. Le corpus contient seulement les points de reprise définis ici; pas d'index sémantique général, de réseau, de marché ou de stockage décentralisé. La branche historique conserve quatre points partiels et le rejet. Le hash n'est ni une signature ni une preuve mathématique. Consulter BENCHMARK_OFFLINE.json pour les objets et compteurs.
