# INVENTIO — Lot 34

Laboratoire hors ligne de discrimination de trois hypothèses thermiques civiles fixes. Aucun modèle généré, accès externe, instrument physique ou agent LLM.

## Exécution

Depuis la racine du paquet (Python 3.10+ et dépendances historiques) :

```sh
python -m inventio examples/lot34/request.json
python -m inventio.demo
python -m unittest discover -s tests -p test_inventio.py -v
```

La configuration accepte uniquement `design` (`repeat`, `diverse_temperature`, `mixed`), `truth` (`A`, `B`, `C`, vérité synthétique du générateur) et `seed` (entier 32 bits non signé). Les rapports sont `inventio.report.v1`. La démonstration persiste neuf branches distinctes dans un répertoire temporaire, avec vérification par rejeu. Les résidus référencent les ambiguïtés et les hypothèses non éliminées. Les rapports complets sont obtenus via la CLI.

## Modèle

Refroidissement passif depuis 313 K vers 293 K. A : C=120000 J/K, G=80 W/K ; B : C=108000 J/K, G=72 W/K ; C : C=120000 J/K, G=88 W/K. Le moteur CYBERNETICA calcule température et chaleur cédée, comparées à la solution analytique et au bilan C(T_initial-T_final). A et B ont le même G/C : leur température seule ne permet pas de les distinguer, même avec une précision parfaite. La calorimétrie permet de différencier ces modèles en principe.

Trois protocoles fixes : six températures à 1800 s ; trois températures à 600 s et trois à 1800 s ; trois températures à 1800 s et trois mesures de chaleur à 1800 s. Les mesures analogiques synthétiques sont converties en bits par seuil. Bruit uniforme indépendant de demi-largeur 1 K ou 200000 J, seuils fixés aux milieux des prédictions A/C (température) ou A/B (chaleur). Les observations répétées représentent des lectures indépendantes conditionnellement au modèle ; aucune dérive ni erreur systématique. Prior uniforme sur trois hypothèses. Les 64 séquences de bits sont énumérées et pondérées par leur probabilité marginale. Le gain attendu est H(H)-E[H(H|Y)], et la précision MAP attendue est la somme pondérée des probabilités postérieures maximales. Les probabilités sont calculées en flottants. Les données analogiques sont conservées mais non utilisées dans l'inférence binaire.

## Résultats

Gain attendu : 0,358500 bit (répétition), 0,299207 bit (températures diversifiées), 0,649516 bit (mixte). Précision MAP attendue : 53,03 %, 51,89 %, 70,92 %. Neuf réalisations illustratives (une graine, trois vérités synthétiques et trois protocoles), aucune estimation empirique de précision généralisable. Les scores attendus sont des sommes exhaustives sur les issues du modèle, non des moyennes des neuf réalisations.

## Limites

Même nombre de lectures, pas même coût physique ou monétaire. Mesures et bruit fictifs, candidats fermés et prior choisi, seuils sélectionnés pour ce banc. Les 6 unités logiques enregistrées par branche ne représentent ni temps CPU ni joules, et ne comprennent pas l'énumération ni le rejeu. La persistance hérite d'INCERTITUDO ; seul CYBERNETICA est appelé pour les prédictions, pas le Monte Carlo du lot 33. Pas d'analyse de sensibilité globale, découverte automatique, falsification générale, sélection adaptative de protocole ou validation physique. Le posterior reste une inférence conditionnelle, aucune suppression de résultat ou conclusion imposée.
