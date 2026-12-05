# INFORMATIO — lot 26 / v3.5

Laboratoire hors ligne de théorie de l'information appliquée aux observations thermiques civiles synthétiques de CYBERNETICA. Aucun capteur réel, réseau ou service externe.

## Reproduction

Depuis la racine du paquet (Python 3.10+, dépendances historiques installées) :

```sh
python -m informatio run examples/lot26/request.json
python -m informatio compare examples/lot26/request.json
python -m informatio demo ./information-demo
python -m informatio verify ./information-demo/information.sqlite3
python -m unittest discover -s tests -p test_informatio.py -v
```

Le démonstrateur exige un répertoire sans base information.sqlite3 existante. Les quatre branches partagent un état initial. Le rapport `informatio.report.v1` contient paramètres, SHA-256 du rapport thermique, observations originales en °C, référence entière en mK relatifs à 0 °C, observations décodées, instants, charge utile hexadécimale, métriques et résidus. Les données manquantes sont `null`, jamais imputées. Les rapports et résidus sont adressés par contenu ; `verify_information` les recalcule et vérifie leur présence. Le rejeu ne débite pas de nouveau budget logique mais consomme du CPU. Les anciennes classes restent inchangées.

## Modèles et limites

- RAW : entier signé 32 bits little-endian par échantillon, arrondi initial à 1 mK. LOSSLESS : zlib niveau 6, sans perte relativement à cette référence (pas aux flottants d'origine).
- QUANTIZED : arrondi au multiple de quantum_mK le plus proche puis zlib. Erreur théorique maximale par rapport au flottant : quantum/2 + 0,5 mK. Les égalités à mi-distance sont arrondies au pair par Python. Les erreurs sont mesurées directement contre les flottants d'origine.
- ERASURE : tirage pseudo-aléatoire indépendant par échantillon, graine explicite ; masque d'un octet par position, entiers des seules valeurs reçues. Pas de simulation de réseau physique. La charge utile inclut ce masque, pas les horodatages ni l'enveloppe JSON ou les métadonnées.
- ENTROPIA : H(X) = -sum p(x) log2 p(x) sur les fréquences empiriques. MUTUA : I(X;Y) = H(X)+H(Y)-H(X,Y), sur classes communes de 1 K, avec symbole d'effacement pour le calcul global. L'estimation conditionnée aux reçus utilise seulement les paires présentes. Ni capacité de canal, ni taux entropique temporel, ni information causale. Estimation empirique potentiellement biaisée sur petit échantillon. Capteur dupliqué = copie identique, pas réplication indépendante.
- FIDELITAS : couverture, erreur absolue moyenne/maximale sur reçus, et égalité exacte à la référence entière. Une couverture nulle donne des erreurs indéfinies. Ne pas comparer des erreurs conditionnelles sans la couverture.
- COMPUTATIO : nombre logique d'échantillons, et mesures de durée CPU et murale séparées dans le benchmark (30 appels de run par stratégie, solveur thermique inclus). Pas de mesure en joules, pas d'inférence de coût financier ni de preuve de rapidité générale. Les mesures temporelles ne font pas partie des rapports rejouables.
- TERRIL : indices effacés et pertes de quantification ; l'original est conservé. Aucun filtrage des conclusions scientifiques. Pas de fusion multisensorielle réelle ni de retour automatique vers STOCKPILE. Aucune validation physique. Le stockage des rapports complets n'est pas réduit au volume de la charge utile.

Paramètres limités à 720 observations par exécution, quantum 1–2000 mK, taux d'effacement 0–1000 pour mille, graine entière 32 bits. Les quatre stratégies utilisent le même modèle thermique mais le recalculent séparément. Le benchmark est un corpus unique, sans validation statistique indépendante. Comparer les tailles de payload, la fidélité et la couverture, pas seulement le nombre d'octets.
