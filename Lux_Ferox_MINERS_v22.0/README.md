# Lux Ferox — MINERS v22.0 MAGNUM OPUS (lots 01–210, compléments historiques)

**15 skills inchangés + infrastructure minière exécutable.** Les lots 01 et 02 restent inclus. Le registre scientifique et le contrat `miner.batch.v1` n'ont pas changé. Le nouveau registre d'acquisition est indépendant.

- [Guide d'exploitation FR](mining/README.md) / [EN](mining/README_EN.md)
- `skills/` : les 15 instructions d'origine (français).
- `shared/` : protocole, schéma et dispatch inchangés.
- `registry.py` : registre d'affirmations atomiques (lot 01/02).
- `mining/` : CLI Python, adaptateurs Crossref/OpenAlex/Zenodo, planificateur, stockage brut JSON, export des notices et résidus, télémétrie.
- `tests/` : tests de non-régression et tests d'acquisition hors ligne.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m mining --store work-store add crossref 'industrial waste heat recovery'
python -m mining --store work-store tick
python -m mining --store work-store tick --online
python -m mining --store work-store stats
python -m mining --store work-store verify
sha256sum -c SHA256SUMS.txt
```

Utiliser Linux/Python 3.10+ sur stockage persistant. Le paquet n'installe pas de skills, ne lance pas de service, ne déploie rien. Les tests réseau sont simulés. Les sources sont des endpoints documentés, pas des accès live certifiés. Les documents intégraux et l'extraction scientifique automatique restent à développer. Voir le guide pour les limites, le routage TERRIL, la sécurité et le raccordement au registre existant. Le manifeste ne s'inclut pas lui-même et n'est pas une signature.

## Extension cumulative v1.3 — Lot 04

Le moteur indépendant `deep_mining` étend la collecte à dix adaptateurs, ajoute la pagination persistante, deux voies de récupération intégrale, un index FTS5 et un registre de prospection. Les commandes historiques restent disponibles. Voir [guide FR](deep_mining/README.md) et [guide EN](deep_mining/README_EN.md). Les essais réseau ont échoué au DNS ; voir `deep_mining/LIVE_PROBE.json`. La validation en production reste ouverte.

## Extension cumulative v1.4 — Lot 05

Le module `industrial_mining` apporte l’acquisition parallèle à quotas persistants, 13 routes réseau (dont deux recherches bibliographiques indirectes) et trois voies d’import autorisé. ASSAY LAB traite PDF, XML, CSV et texte, conserve les originaux et résidus, et indexe les résultats. Voir [guide FR](industrial_mining/README.md) et [EN](industrial_mining/README_EN.md). Les 73 tests locaux passent ; la résolution DNS des 11 hôtes échoue dans le conteneur. Aucune validation live ni installation.

## Extension cumulative v1.5 — Lot 06

`autonomous_mining` ajoute l'ordonnancement récurrent, les files spécialisées, l'import automatique de lots, les routes WIPO SFTP et Google Patents WO (BigQuery), la récupération et réinjection TERRIL, ainsi que le benchmark et des recettes de déploiement. Voir [FR](autonomous_mining/README.md) et [EN](autonomous_mining/README_EN.md). Les anciens moteurs restent compatibles. Les routes distantes nouvelles sont testées sur doubles uniquement ; aucune validation live ni installation.

## Extension cumulative v1.6 — Lot 07

`concentrator` produit des instantanés structurés, regroupe les fiches sans perdre leurs origines, harmonise les unités prises en charge, distingue les résidus et la quarantaine et raccorde les tâches documentaires en attente. Voir [FR](concentrator/README.md) et [EN](concentrator/README_EN.md). Les tests locaux ne valident pas la collecte réseau.

## Extension cumulative v1.7 — Lot 08

`blast_furnace` transforme les instantanés du concentrateur en briques candidates, conserve les preuves, compare les interfaces déclarées et les équations affines adimensionnelles, cartographie les dépendances et produit une file persistante de résidus. [Guide FR](blast_furnace/README.md) / [EN](blast_furnace/README_EN.md). Aucune validation scientifique automatique, aucun déploiement. Le consommateur TERRIL du lot 06 et l'invocation des skills restent à raccorder.

## Extension cumulative v1.8 — Lot 09

`refinery` ajoute les profils matériaux architecturés, métamatériaux, biomimétisme et autres familles transversales, le contrôle dimensionnel exact de polynômes déclarés, les intervalles et les origines de preuve déclarées. [FR](refinery/README.md) / [EN](refinery/README_EN.md). Les campagnes proposées sont dans `refinery/CAMPAIGNS.json`. Aucun passage automatique à une maturité supérieure, aucune collecte live ni invocation automatique des skills.

## Extension cumulative v1.9 — Lot 10

`alloy_lab` produit des hypothèses de composition et explore un stratifié thermique biphasé idéal avec fractions rationnelles, intervalles, contraintes et front de Pareto. Les liens biomimétiques restent des hypothèses ; les variantes rejetées sont conservées dans une file idempotente. [FR](alloy_lab/README.md) / [EN](alloy_lab/README_EN.md). Démonstration : `python -m alloy_lab.demo`. Aucun solveur général, ni validation scientifique, ni déploiement.

## Extension cumulative v2.0 — Lot 11

TECH STOCKPILE : registre SQLite versionné, 11 types d’entrées, recherche par fonction et propriétés, historique et rejeu amont. Voir [FR](stockpile/README.md) et [EN](stockpile/README_EN.md). Démonstrateur : `python -m stockpile.demo`. Aucun déploiement ni validation scientifique.

## Extension cumulative v2.1 — Lot 12

`tech_forge/` : conception civile déterministe à partir du stock, contraintes exactes, front de Pareto, nomenclatures et files de travail. [Guide FR](tech_forge/README.md) / [EN](tech_forge/README_EN.md). Démonstration : `python -m tech_forge.demo`. Pas de fabrication ni de validation scientifique.

## Extension cumulative v2.2 — Lot 13

`digital_workshops` consomme les dossiers de la forge vérifiés par rejeu, génère des modèles OpenSCAD, résout la conduction 1D par volumes finis rationnels, compare les résultats, calcule les bilans matière et enregistre des reçus persistants. Six capacités limitées sont exécutables, quatre ateliers restent au catalogue. Voir [FR](digital_workshops/README.md) et [EN](digital_workshops/README_EN.md). Aucune validation physique.

## Extension cumulative v2.3 — Lot 14

`virtual_labs` rejoue les dossiers des ateliers, exécute une conduction 2D par volumes finis, des benchmarks synthétiques de treillis, RC et cinématique, produit un maillage gyroïde et un manifeste de scène, puis conserve résultats et résidus dans un registre SQLite. [FR](virtual_labs/README.md) / [EN](virtual_labs/README_EN.md). Dépendances supplémentaires dans `virtual_labs/requirements.txt`. Aucun essai physique, optimisation évolutionnaire ou déploiement.

## Extension cumulative v2.4 — Lot 15

- `morphogenesis/` : cinq générateurs géométriques, évolution à graines fixes, sélection Pareto, généalogie et revalorisation des variantes. [Guide FR](morphogenesis/README.md) / [EN](morphogenesis/README_EN.md).
- `examples/lot15/` : rapport complet et maillage de diagnostic, non fabricable en l’état (contrôle des arêtes négatif).
- NIDUS FEROX : proposition de nom de travail pour le futur environnement virtuel ; voir [note de nommage](morphogenesis/NAMING.md).
- Démonstration : `python -m morphogenesis.demo --output ./work-lot15`. Aucune validation physique ni déploiement.

## Extension cumulative v2.5 — Lot 16

`nidus_ferox/` : noyau headless, état computationnel versionné, branches persistantes, registre NOMOS de trois modèles, exécution locale parallèle bornée, import vérifié du lot 15, réévaluation des lignées et bilan matière synthétique. [Guide FR](nidus_ferox/README.md) / [EN](nidus_ferox/README_EN.md). Démonstration : `python -m nidus_ferox.demo --output ./work-lot16`. Pas de rendu ni calibration physique, pas de déploiement, agents LLM, couplage multiphysique ou réinjection automatique dans STOCKPILE.

## Lot 17 — NOMOS, SCALA & NEXUS (v2.6)
Extension additive `physical_framework/` : transfert de conductivité du stratifié vers un modèle thermique-hygrique concentré, intégration couplée, conservation, comparaison de tolérances et calibration de refroidissement sec sur corpus synthétique avec contrôle hors ajustement. États et budgets NIDUS partagés, conservation des divergences. Guides [FR](physical_framework/README.md) / [EN](physical_framework/README_EN.md). Démonstrateur `python -m physical_framework.demo`. Aucun essai physique ni déploiement.

## Lot 18 — SYNAPSE

Interface de recherche déterministe raccordée à NIDUS : catalogue, plans de contrastes thermiques civils, évaluations, mémoire et TERRIL. [FR](synapse/README.md) / [EN](synapse/README_EN.md). `python -m synapse.demo`. Aucun LLM ni exécution physique; résultats conditionnels aux modèles.

## Lot 19 — ECOGENESIS (v2.8)
Premier modèle de flux circulaires et bilans de ressources, raccordé à NIDUS par `EcoWorld`. [FR](ecogenesis/README.md) / [EN](ecogenesis/README_EN.md). Démonstrateur fictif de papier, sans validation physique ni déploiement.

## Lot 20 — BIOSPHERA (v2.9)

Écologie abstraite à deux guildes, bilans exacts, perturbation, contraste de récupération, branches persistantes et rejeu. Voir `biosphera/README.md` et `biosphera/README_EN.md`. Aucun organisme réel ni validation physique.

## Lot 21 — NOOSPHERA (v3.0)

Comparaison de quatre stratégies de coordination sur 24 tâches thermiques civiles, signaux stigmergiques, réservations simulées, observations et résidus persistants dans NIDUS. [FR](noosphera/README.md) / [EN](noosphera/README_EN.md). `python -m noosphera demo work-lot21`. Pas de LLM, de système distribué réel ou de validation physique.

## Lot 22 — AUTONOMIA COLLECTIVA

Atelier numérique civil borné, quatre politiques comparées, coûts nominaux hétérogènes, indisponibilité simulée et calcul numérique parallèle. [FR](autonomia_collectiva/README.md) / [EN](autonomia_collectiva/README_EN.md).

## Extension cumulative v3.2 — Lot 23 CYBERNETICA

Régulation thermique civile hors ligne : quatre lois de commande comparées, bilans énergétiques en SI, historique complet et branches NIDUS. La régulation porte sur la variable physique, pas sur les conclusions scientifiques. Voir [FR](cybernetica/README.md) / [EN](cybernetica/README_EN.md). Aucune commande matérielle. 15 nouveaux tests, 371 tests cumulés.

## Lot 24 — ENERGIA (v3.3)

Banc de récupération thermique civile à températures fixes, bilans en joules et exergie rationnelle, stockage idéal et intégration à la persistance NIDUS. [FR](energia/README.md) / [EN](energia/README_EN.md). Aucune validation physique ni conversion des budgets conventionnels antérieurs.

## Extension cumulative v3.4 — Lot 25 : MATERIA PRIMA

Bilan exact par constituant, tri civil synthétique à une ou deux passes, pureté et récupération, appel réel à ENERGIA pour le service thermique auxiliaire, registre NIDUS et résidus. [FR](materia_prima/README.md) / [EN](materia_prima/README_EN.md). Aucune validation physique. 409 tests exécutés avec succès.

## Extension cumulative v3.5 — Lot 26 INFORMATIO

Laboratoire informationnel hors ligne raccordé à CYBERNETICA et à la persistance NIDUS : entropie empirique, information mutuelle, codec zlib, quantification, effacements, couverture et fidélité. Comptabilité des échantillons et mesures CPU séparées. Voir [FR](informatio/README.md) / [EN](informatio/README_EN.md). Aucune validation physique ou fusion multisensorielle réelle.

## Extension cumulative v3.6 — Lot 27

`computatio` compare les appels thermiques séquentiels, parallèles et mis en cache, sans modifier les observations scientifiques. [FR](computatio/README.md) / [EN](computatio/README_EN.md). Benchmark local, pas de déploiement.

## Extension cumulative v3.7 — Lot 28

ORGANUM : banc intégré civil matière/énergie/information/calcul. [FR](organum/README.md) / [EN](organum/README_EN.md). Le seul fichier technique hérité modifié est `informatio/engine.py` pour exposer le rapport thermique partagé.

## Extension cumulative v3.8 — Lot 29 SYMBIOSIS

[FR](symbiosis/README.md) / [EN](symbiosis/README_EN.md). Cascade thermique civile hors ligne : horloge commune, port thermique dérivé de CYBERNETICA, service auxiliaire MATERIA / ENERGIA, assemblage ORGANUM, cache COMPUTATIO et branches NIDUS. 20 nouveaux tests, 485 tests cumulés réussis. Hypothèses idéalisées, aucune validation physique.

## Extension cumulative v3.9 — Lot 30 RETICULUM

[FR](reticulum/README.md) / [EN](reticulum/README_EN.md). Banc thermique civil hors ligne : trois topologies fixes, deux services, bilans exacts par nœud, stockage, perturbations et comparaison de Pareto descriptive. Neuf branches persistantes. 20 nouveaux tests, 505 tests cumulés réussis. Aucune validation physique.

## Extension cumulative v4.0 — Lot 31 MORPHODYNAMICA

[FR](morphodynamica/README.md) / [EN](morphodynamica/README_EN.md). Diffusion passive hors ligne sur quatre géométries fixes, spectre du laplacien, conservation exacte des bilans, huit branches NIDUS et rejeu. Comparaison descriptive, budgets de conductance différents. Aucun déploiement ni validation physique.

## Extension cumulative v4.1 — Lot 32

MULTISCALA réduit les neuf cellules thermiques de MORPHODYNAMICA à trois groupes ou un groupe, conserve exactement l'énergie, teste la fermeture des moyennes et distingue les erreurs locales des erreurs moyennes. Démonstrateur : `python -m multiscala.demo`. [FR](multiscala/README.md) / [EN](multiscala/README_EN.md). Aucune validation physique, économie globale mesurée ni sélection adaptative d'échelle.

## Extension cumulative v4.2 — Lot 33 INCERTITUDO

Laboratoire thermique passif d'incertitudes : bornes rationnelles de G/C, propagation Monte Carlo à trois hypothèses de dépendance, sensibilité locale et raffinement numérique nominal. Appel au moteur CYBERNETICA et persistance NIDUS via MULTISCALA. Neuf variantes, aucune validation physique. Guides [FR](incertitudo/README.md) / [EN](incertitudo/README_EN.md).

## Extension cumulative v4.3 — Lot 34 INVENTIO

Trois protocoles fixes de discrimination thermique, six observations binaires chacun, énumération des 64 issues, gain informationnel attendu et ambiguïtés structurelles. Persistance NIDUS via INCERTITUDO. [FR](inventio/README.md) / [EN](inventio/README_EN.md). Aucune validation physique ni découverte automatique.

## Extension cumulative v4.4 — Lot 35 HEURISTICA

Comparaison hors ligne de quatre méthodes pour le refroidissement passif d'INVENTIO : exponentielle, Euler, RK4, Taylor rationnel. Référence Decimal à 70 chiffres, erreurs et compteurs distincts, 13 variantes persistantes et rejeu, mesures CPU séparées. [FR](heuristica/README.md) / [EN](heuristica/README_EN.md). Aucune validation physique ni sélection automatique générale.

## Extension cumulative v4.5 — Lot 36 FORMALIS

Normalisation rationnelle exacte de neuf spécimens fixes, contrôle dimensionnel SI, équivalence des seconds membres adimensionnels, deux rejets documentés, persistance NIDUS. 23 nouveaux tests. [FR](formalis/README.md) / [EN](formalis/README_EN.md). Aucune validation physique ni preuve symbolique générale.

## Lot 37 — ANALOGIA (v4.6)

Banc hors ligne à catalogue public synthétique fixe : transfert de trois méthodes HEURISTICA sur des équations normalisées par FORMALIS. Cinq cibles, 15 paires dont 9 compatibles, 27 évaluations effectives. Comparaison de visibilité locale et commune : 1/5 contre 3/5 cibles satisfaisant une tolérance adimensionnelle illustrative de 1e-6 sur trois instants. Deux transferts interdomaines qualifiés; six incompatibilités conservées. Pas de conclusion sur les SAP réels, pas de mesure d'économie CPU, pas de découverte automatique. Voir `analogia/README.md` et `analogia/README_EN.md`.

## Lot 38 — SYNTHESIS (v4.7)

Composition hors ligne de deux cellules thermiques passives : échange interne et pertes ambiantes proportionnelles aux capacités. Huit simulations, bilans rationnels exacts, vérification modale à 200 états, comparaison continue via ANALOGIA/HEURISTICA, quatre incompatibilités de ports conservées. Rapport persistant NIDUS, rejeu et guides [FR](synthesis/README.md) / [EN](synthesis/README_EN.md). Aucune composition automatique, validation physique ou économie CPU revendiquée.

## Lot 39 — EMERGENTIA (v4.8)
Laboratoire hors ligne de formes normales mathématiques adimensionnelles : fourche supercritique et dynamique planaire radiale avec ou sans rotation. 16 simulations fixes, RK4 et référence analytique, rapport persistant et résidus dans NIDUS. Voir [FR](emergentia/README.md) / [EN](emergentia/README_EN.md). Aucune validation physique ni découverte automatique de bifurcations.

## Lots 40–42 — Campagne spatiale (v4.9 → v5.0 → v5.1)

- [MORPHOSPATIA](morphospatia/README.md) / [EN](morphospatia/README_EN.md): instabilité linéaire de deux champs abstraits sur un anneau.
- [MORPHOSTASIS](morphostasis/README.md) / [EN](morphostasis/README_EN.md): ajout d'une saturation cubique mathématique, comparaison de profils et contrôles.
- [SPATIAL VERITAS](spatial_veritas/README.md) / [EN](spatial_veritas/README_EN.md): contrôle spectral continu et raffinement spatio-temporel. Le mode 4 constitue un contre-exemple de maille grossière, conservé dans TERRIL.

```sh
python -m spatial_veritas.campaign
python -m unittest discover -s tests -p test_spatial_campaign.py -v
```

Les trois lots sont livrés dans la même archive cumulative, sans archives intermédiaires. Tous les exemples sont des équations abstraites adimensionnelles, pas une validation physique ou une simulation de procédé matériel. La référence du lot 40 valide le modèle semi-discret, pas le continuum. Les lots 41–42 ne démontrent pas la stabilité globale. Le lot 42 est la première correction de l'interprétation du spectre du lot 40, pas une suppression de ses observations.

## Lots 43–45 — ADAPTATIO · MORPHOMETRIA · MORPHOGENESIS II

Campagne fixe hors ligne : sélection spectrale avec référence continue, interpolation adaptative sur échantillons existants, descripteurs périodiques, conversion en motifs visuels SVG 2D. Appel au générateur historique du lot 15 à titre de comparaison. Aucun solveur PDE adaptatif ni validation physique. `python -m morphogenesis_ii.campaign` : exécution et rejeu dans NIDUS. Guides FR/EN et benchmarks dans chaque module. Les versions intermédiaires 5.2/5.3 sont documentées, seule la v5.4 est empaquetée.

## Extension cumulative v5.7 — Lots 46 à 48

- [MEMORIA SCIENTIFICA](memoria_scientifica/README.md) : index figé de 40 benchmarks historiques et provenance des résidus.
- [EPISTEME](episteme/README.md) : cinq affirmations explicites et références vérifiables.
- [REVALORISATIO](revalorisatio/README.md) : deux expériences de réemploi local, spectre et taille des représentations.

`python -m revalorisatio.campaign` produit un rapport composite et son rejeu dans NIDUS (base temporaire). Aucun déploiement, accès externe, validation physique ou économie CPU revendiquée. Le corpus est borné à v5.4, pas auto-actualisé. Les dépendances scientifiques historiques NumPy et SciPy sont requises pour cette campagne.

## Extensions cumulatives v5.8–v6.0 — Lots 49–51

CARTOGRAPHIA cartographie les imports statiques et références explicites du corpus v5.7 figé (43 benchmarks, 165 sources Python). GENEALOGIA conserve les occurrences répétées et recouvrements sans inférer une indépendance scientifique. LACUNA audite 30 cases du banc spatial : 21 documentées et 9 lacunes, plus une limite de validation physique. Les trois rapports sont persistés et rejoués dans NIDUS. [CARTOGRAPHIA FR](cartographia/README.md) / [EN](cartographia/README_EN.md), [GENEALOGIA FR](genealogia/README.md) / [EN](genealogia/README_EN.md), [LACUNA FR](lacuna/README.md) / [EN](lacuna/README_EN.md). Démonstrateur : `python -m lacuna.campaign`. Analyse documentaire bornée, pas de nouveau solveur PDE ni de validation physique.

## v6.3 — Campagne historique et préhistorique

- 50 bis : `genealogia_historica/`, datation des témoins, filiation documentaire et reconstruction conditionnelle.
- 51 bis : `palaeologia/`, motifs décoratifs synthétiques et masques de données manquantes.
- 52 : `quaestio/`, quatre hypothèses finies.
- 53 : `discriminatio/`, gain informationnel de trois protocoles fixes.
- 54 : `validatio/`, vérification exhaustive et persistance/rejeu NIDUS.

`python -m validatio.campaign` ; corpus et rapport dans `examples/lot54/`. Aucun corpus archéologique réel traité, aucune validation historique ou physique. Le corpus LACUNA v6.0 reste figé ; ses neuf lacunes PDE ne sont pas comblées par cette campagne. Guides FR/EN séparés dans chaque module. Les cinq extensions sont livrées ensemble ; pas d’archives intermédiaires.

## Lots 55–57 : vision et convergence

- [RUPESTRIS VISION FR](rupestris_vision/README.md) / [EN](rupestris_vision/README_EN.md) : segmentation RGB et classification synthétique, import local de photos.
- [COGNITIO HISTORICA FR](cognitio_historica/README.md) / [EN](cognitio_historica/README_EN.md) : contre-exemple probabiliste exact de non-identifiabilité.
- [PALAEOSYNTHESIS FR](palaeosynthesis/README.md) / [EN](palaeosynthesis/README_EN.md) : rapport persistant avec provenance.

Corpus réel référencé mais non téléchargé, aucune validation archéologique. Démos hors ligne uniquement.

## Extension cumulative v6.9 — Lots 58–60

CONVERGENTIA, AFFORDANTIA et COGNITIO GEOMETRICA : six aires rectangulaires, 18 contraintes de support et 495 motifs cycliques, dont une paire homométrique non congruente. Voir [FR](cognitio_geometrica/README.md) et [EN](cognitio_geometrica/README_EN.md). Exécuter `python -m cognitio_geometrica.campaign`. Aucun corpus archéologique réel ni modèle neuronal validé.

## Lots 61–63 — INVERSIO, REPRESENTATIO, COMPLEMENTARITAS

- [INVERSIO FR](inversio/README.md) / [EN](inversio/README_EN.md) : inverse fini de motifs circulaires.
- [REPRESENTATIO FR](representatio/README.md) / [EN](representatio/README_EN.md) : partitions et entropies sous deux distributions initiales.
- [COMPLEMENTARITAS FR](complementaritas/README.md) / [EN](complementaritas/README_EN.md) : observations complémentaires et ambiguïté sous erreur bornée.
- `python -m complementaritas.campaign` : démonstrateur persistant temporaire, sans acquisition externe.

Le catalogue synthétique de 495 configurations ne constitue pas un corpus archéologique. Les 29 classes sont distinguées par autocorrélation et intervalle maximal exact ; une erreur de ±1 position conserve l’ambiguïté de la paire homométrique.

## Extension cumulative v7.8 — Lots 64 à 69

- Lot 64: [OBSERVABILITAS FR](observabilitas/README.md) / [EN](observabilitas/README_EN.md)
- Lot 65: [IDENTIFICATIO FR](identificatio/README.md) / [EN](identificatio/README_EN.md)
- Lot 66: [SENSORIUM FR](sensorium/README.md) / [EN](sensorium/README_EN.md)
- Lot 67: [QUORUM SCIENTIFICUM FR](quorum_scientificum/README.md) / [EN](quorum_scientificum/README_EN.md)
- Lot 68: [POLYSCOPIA FR](polyscopia/README.md) / [EN](polyscopia/README_EN.md)
- Lot 69: [QUORUM VERITAS FR](quorum_veritas/README.md) / [EN](quorum_veritas/README_EN.md)

Banc fini exact, 162 états thermiques synthétiques, 512 sous-ensembles de lectures sur deux profils, comparaison géométrique héritée, contre-exemples de biais commun. `python -m quorum_veritas.campaign`. Aucune validation physique ni déploiement.

## Extension cumulative v8.1 — Lots 70–72

PERTINENTIA, PARCIMONIA et QUORUM DYNAMICA : partitions exactes du catalogue thermique synthétique, coût nominal et journal de révisions borné. Aucun accès extérieur ni validation physique. Guides [70 FR](pertinentia/README.md) / [EN](pertinentia/README_EN.md), [71 FR](parcimonia/README.md) / [EN](parcimonia/README_EN.md), [72 FR](quorum_dynamica/README.md) / [EN](quorum_dynamica/README_EN.md). Démonstrateur : `python -m quorum_dynamica.campaign`.

## Extension cumulative v8.4 — Lots 73–75

Comparaison exacte des modèles thermiques discrets : [MODEL PLURALIS](model_pluralis/README.md), [DIVERGENTIA](divergentia/README.md), [METAMODELIS](metamodelis/README.md). Guides EN dans chaque module. `python -m metamodelis.campaign` : campagne locale, trois sous-rapports, persistance NIDUS, neuf résidus. Bilan global identique mais erreurs locales différentes, sans validation physique.

## Extension cumulative v8.7 — Lots 76–78

- [FIDELITAS FR](fidelitas/README.md) / [EN](fidelitas/README_EN.md) : comparaison exacte des représentations.
- [TRANSITIO FR](transitio/README.md) / [EN](transitio/README_EN.md) : transition bornée, perte de l’écart.
- [OECONOMIA COMPUTATIONALIS FR](oeconomia_computationalis/README.md) / [EN](oeconomia_computationalis/README_EN.md) : chronométrage séparé et erreurs.

`python -m oeconomia_computationalis.campaign` : démonstrateur hors ligne avec rejeu. Corpus synthétique fixe, pas de déploiement.

## Extension cumulative v9.0 — Lots 79 à 81

- [MEMORIA COMPUTATIONALIS](memoria_computationalis/README.md) / [EN](memoria_computationalis/README_EN.md) : cache de récurrences rationnelles.
- [ISOMORPHIA](isomorphia/README.md) / [EN](isomorphia/README_EN.md) : trois modèles à RHS normalisé commun, contrôles négatifs.
- [CALCULUS COMMUNIS](calculus_communis/README.md) / [EN](calculus_communis/README_EN.md) : 54 demandes, 3 stratégies, contrôle exact indépendant et chronométrage séparé.

```sh
python -m calculus_communis.campaign
```

Banc fixe hors ligne. Aucune validation physique. Le cache est local au lot de calcul, les rapports sont persistants.

## Extension cumulative v9.1 — Lots 79 bis, 80 bis et 81 bis

- [MEMORIA PERSISTENS FR](memoria_persistens/README.md) / [EN](memoria_persistens/README_EN.md) : ACTUM, points de reprise locaux persistants et branche historique.
- [ISOMORPHIA FORMALIS FR](isomorphia_formalis/README.md) / [EN](isomorphia_formalis/README_EN.md) : certificats algébriques fixes vérifiés par Python.
- [CALCULUS VERITAS FR](calculus_veritas/README.md) / [EN](calculus_veritas/README_EN.md) : vérification arithmétique distincte, contrôles négatifs, rapport et base SQLite exemple.

`python -m calculus_veritas.campaign` ; `examples/lot81bis/`. Deux récurrences fixes, aucune preuve ZK, signature, fédération, marché, validation physique ou déploiement. Aucun coût de vérification inclus dans le compteur des mises à jour évitées.

## Extension cumulative v9.4 — Lots 82–84

- [GRAPHUS COMPUTATIONALIS — Lot 82](graphus_computationalis/README.md) / [EN](graphus_computationalis/README_EN.md)
- [FACTORIZATIO — Lot 83](factorizatio/README.md) / [EN](factorizatio/README_EN.md)
- [COMPILATIO SCIENTIFICA — Lot 84](compilatio_scientifica/README.md) / [EN](compilatio_scientifica/README_EN.md)

`python -m compilatio_scientifica.campaign` : graphes fixes, partage structurel, comparaison exacte, références ACTUM et rejeu. Chronométrage séparé, sans validation physique ni déploiement.

## Extension cumulative v9.7 — Lots 85–87

- [85 — SUBSTRATA FR](substrata/README.md) / [EN](substrata/README_EN.md)
- [86 — COMPUTATIO HETEROGENEA FR](computatio_heterogenea/README.md) / [EN](computatio_heterogenea/README_EN.md)
- [87 — FRUGALITAS PHYSICA FR](frugalitas_physica/README.md) / [EN](frugalitas_physica/README_EN.md)

`python -m frugalitas_physica.campaign` : benchmark CPU fixe, cinq modes arithmétiques, référence exacte du lot 84, scénarios énergétiques hypothétiques. Aucune mesure énergétique ou exécution sur accélérateur.

## Extension cumulative v10.0 — Lots 88–90

- [88 — GEMINUS DIGITALIS FR](geminus_digitalis/README.md) / [EN](geminus_digitalis/README_EN.md)
- [89 — GENERALISATIO FR](generalisatio/README.md) / [EN](generalisatio/README_EN.md)
- [90 — DEEPTECH VERITAS FR](deeptech_veritas/README.md) / [EN](deeptech_veritas/README_EN.md)

`python -m deeptech_veritas.campaign` : prototype thermique synthétique, ajustement polynomial rationnel, topologies inédites, contrôle de conservation et erreurs, chronométrage séparé. Aucun jumeau physique connecté ni validation physique.

## Extension cumulative v10.3 — Lots 91–93

- [91 — INVARIANTIA PHYSICA FR](invariantia_physica/README.md) / [EN](invariantia_physica/README_EN.md)
- [92 — EXTRAPOLATIO FR](extrapolatio/README.md) / [EN](extrapolatio/README_EN.md)
- [93 — SURROGATUS HYBRIDUS FR](surrogatus_hybridus/README.md) / [EN](surrogatus_hybridus/README_EN.md)

`python -m surrogatus_hybridus.campaign` : 24 cas thermiques synthétiques, modèle contraint, encadrement spectral rationnel, comparaison hybride avec préfixe partagé, conservation des contre-exemples et rejeu. Aucun jumeau physique connecté ni mesure énergétique.

## Extension cumulative v10.6 — Lots 94–96

- [94 — CERTITUDO NUMERICA FR](certitudo_numerica/README.md) / [EN](certitudo_numerica/README_EN.md)
- [95 — SPECTRALIA FR](spectralia/README.md) / [EN](spectralia/README_EN.md)
- [96 — RESOLUTIO MULTISCALA FR](resolutio_multiscala/README.md) / [EN](resolutio_multiscala/README_EN.md)

`python -m resolutio_multiscala.campaign` : 30 cas thermiques, 78 couples résolution-cas, trois bornes exactes, moments spectraux, résolution temporelle, rejeu. Diagnostics flottants et timings séparés. Pas de raffinement spatial, validation physique ou mesure énergétique.


## v10.9 — lots 97–99

RECUPERATIO SCIENTIFICA, THEOREMATA et EXPERIMENTUM CRUCIS : reproduction de 28 occurrences de résidus, cinq contrôles polynomiaux exacts, trois lemmes documentés, comparaison de 36 cas thermiques synthétiques. Le rapport NIDUS référence les lots 90, 93 et 96. Guides FR/EN et benchmarks dans les trois modules. Chronométrage séparé dans experimentum_crucis/TIMING.json.

```sh
python -m experimentum_crucis.campaign
python -m unittest discover -s tests -v
```

## Extension cumulative v11.2 — Lots 100–102

CORPUS SCIENTIFICUM indexe 117 fichiers historiques par métadonnées et empreintes. NEXUS EPISTEMICUS relie 14 nœuds par 11 relations typées. EMERGENTIA SCIENTIFICA vérifie une déduction modale exacte sur 17/36 configurations et utilise la méthode du lot 99 pour les 19 autres (145 applications du Laplacien contre 190). Voir les guides [CORPUS](corpus_scientificum/README.md), [NEXUS](nexus_epistemicus/README.md), [EMERGENTIA](emergentia_scientifica/README.md). Pas de découverte autonome, de validation physique ni de déploiement.

## v11.5 — SCIENTIA COMPOSITA (103–105)

- [103 — COMBINATORIA SCIENTIFICA](combinatoria_scientifica/README.md) ([EN](combinatoria_scientifica/README_EN.md))
- [104 — TRANSFORMATIO](transformatio/README.md) ([EN](transformatio/README_EN.md))
- [105 — DEMONSTRATIO](demonstratio/README.md) ([EN](demonstratio/README_EN.md))

42 sorties exactes, 15 relations vérifiées, 133 applications du Laplacien contre 336. Coût CPU local supérieur au solveur direct sur le corpus historique. Voir `examples/lot105/REPORT.json`, `demonstratio/TIMING.json` et `TEST_REPORT.txt`.


## v11.8 — UNIVERSALITAS MATHEMATICA (106–108)

42 fixtures fixes, trois domaines passifs, 126 sorties rationnelles exactes. Correspondances déclarées, vérifiées et mutualisées; distinction des invariants physiques. Voir [CANONICA](canonica/README.md), [TRANSLATIO](translatio_scientifica/README.md), [INVARIANTIA](invariantia_universalis/README.md). Rapport `examples/lot108/REPORT.json`. Aucune validation physique.

## v12.1 — MORPHISMUS SCIENTIFICUS

Lots 109–111 : [MORPHISMUS](morphismus/README.md), [DUALITAS](dualitas/README.md), [COMMUTATIVITAS](commutativitas/README.md). Extension [OXYGENA SCIENTIFICA](oxygena_scientifica/README.md) : quatre panels fixes, pas des agents autonomes. Rapport déterministe et rejeu NIDUS : `python -m commutativitas.campaign`.

## Extension cumulative v12.4 — lots 112–114 (IGNIS SCIENTIFICUS)

- [HETERODOXIA](heterodoxia/README.md) : corpus mathématique et hypothèses.
- [DIVERGENTIA COGNITIVA](divergentia_cognitiva/README.md) : cinq heuristiques statiques à budget égal.
- [IGNIS SCIENTIFICUS](ignis_scientificus/README.md) : comparaison et rejeu NIDUS.
- 108 structures, 240 panels, 1 920 sélections. Banc fixe hors ligne, aucune exécution agentique ni mesure énergétique.

## Extension cumulative v12.7 — Lots 115–117

POLYPHONIA, AGON SCIENTIFICUS et FECUNDITAS comparent sept stratégies fixes sur 108 graphes, avec quatre budgets et des prédictions partielles explicites. 1 344 panels, 13 440 sélections, 997 propositions redondantes écartées. Comparaison nominale à nombre d’essais égal, sans mesure CPU ni conclusion historique. [FR](fecunditas/README.md) / [EN](fecunditas/README_EN.md). Rapport et rejeu : `examples/lot117/REPORT.json`, `python -m fecunditas.campaign`.

## Extension cumulative v13.0 — Lots 118–120 — PRESSIO SCIENTIFICA

Rejeu hors ligne sous tarifs nominaux, déduplication des preuves et perturbations de graphes fixes : [PRESSIO](pressio/README.md), [ANTI-SLOP](anti_slop_scientificum/README.md), [PERTURBATIO](perturbatio/README.md). Rapport `examples/lot120/REPORT.json`, rejeu `python -m perturbatio.campaign`. Aucune mesure énergétique ou validation physique.


## v13.3 — DYNAMICA EPISTEMICA

Lots 121–123 : [STAGNATIO](stagnatio/README.md), [NOVITAS](novitas/README.md), [MUTATIO EPISTEMICA](mutatio_epistemica/README.md). Audit fini hors ligne, réutilisation des corpus 114 et 120, signatures de nouveauté et révision des hypothèses avec témoins. Aucun résultat physique ni autonomie générale revendiqués.

## v13.6 — DISCONTINUITAS SCIENTIFICA (124–126)

- [PARADIGMA](paradigma/README.md) : comparaison des représentations.
- [ANOMALIA](anomalia/README.md) : témoins de collision.
- [DISCONTINUITAS](discontinuitas/README.md) : identité exacte du défaut de commutation.
- `python -m discontinuitas.campaign` : démonstrateur et rejeu NIDUS.

## v13.9 — ABDUCTIO SCIENTIFICA (127–129)

- [ABDUCTIO](abductio/README.md) : comparaison exacte des explications.
- [PARSIMONIA EXPLICATIVA](parsimonia_explicativa/README.md) : coût descriptif nominal.
- [PRAEDICTIO](praedictio/README.md) : 384 nouveaux cas étiquetés, extension aux partitions inégales et à trois blocs.

Exécution : `python -m praedictio.campaign`. Corpus synthétique, sans revendication de validation physique.

### Contrôle de non-régression v13.9

Python 3.13.5 : 1 404 tests exécutés, 1 403 réussis, 1 échec hérité (`test_physical_framework.ModelTests.test_coupled_balance`). Le résidu d'eau flottant vaut 6.938893903907228e-18 kg, sous le seuil du modèle 1e-12 kg mais différent du zéro exact exigé par le test. Échec reproduit isolément dans v13.9 et dans l'archive v13.6 extraite séparément. Aucun test ni modèle historique n'a été changé. Voir `TEST_REPORT.txt` et `examples/lot129/TEST_PHYSICAL_RECHECK.txt`, `TEST_PHYSICAL_V13_6.txt`. Les 15 nouveaux tests passent.

## v14.2 — CAUSALITAS SCIENTIFICA (130–132)

- [CAUSALITAS](causalitas/README.md)
- [INTERVENTIO](interventio/README.md)
- [CONTRAFACTUALIS](contrafactualis/README.md)

Quatre modèles binaires fixes, 16 interventions mono-cible et 16 requêtes contrefactuelles conditionnelles. Un test historique du lot 17 est corrigé : la tolérance hydrique de 1e-12 kg déjà présente dans le modèle remplace l’égalité flottante stricte. Voir `examples/lot132/LOT17_TEST_FIX.diff`. Le modèle physique est inchangé.

## Lots 133–135 — EXPLORATIO SCIENTIFICA

- [QUAESTIO OPTIMA](quaestio_optima/README.md) : information par observation binaire.
- [EXPERIMENTUM OPTIMUM](experimentum_optimum/README.md) : comparaison exhaustive des protocoles fixes à budget nominal ≤ 8.
- [IGNORANTIA STRUCTURALIS](ignorantia_structuralis/README.md) : classes d’équivalence et bornes contrefactuelles.

Banc fermé à quatre SCM synthétiques hérités du lot 132 ; aucun contrôle de système physique.

## Lots 136–138 — ROBUSTITAS EPISTEMICA

- [ROBUSTITAS BAYESIANA](robustitas_bayesiana/README.md) : sensibilité à 35 priors.
- [OBSERVABILITAS II](observabilitas_ii/README.md) : perte d’information par agrégation.
- [VALIDATIO TRANSVERSALIS](validatio_transversalis/README.md) : adaptation et seuils de décision sur un banc synthétique distinct.

Motivation neurocognitive et métascientifique : `examples/lot138/NEUROSCIENCE_METASCIENCE.md`. Aucun modèle neuronal validé ni sujet humain.

## v15.1 — PLASTICITAS SCIENTIFICA (139–141)

- [EGO SCIENTIFICUM](ego_scientificum/README.md)
- [INERTIA INSTITUTIONALIS](inertia_institutionalis/README.md)
- [PLASTICITAS EPISTEMICA](plasticitas_epistemica/README.md)

Finite synthetic binary paths, no human data or known change dates for the compared rules. Fixed symmetric hazard, myopic switching costs. Exact rational results; see `examples/lot141/REPORT.json` and `TEST_REPORT.txt`.

## Extension cumulative v15.4 — Lots 142–144

[CALIBRATIO](calibratio/README.md), [DEVIATIO](deviatio/README.md), [MEMORIA ADAPTIVA](memoria_adaptiva/README.md). Banc probabiliste synthétique, calibration et mémoire; pas de modèle neurologique. Rejeu : `python -m memoria_adaptiva.campaign`.

## Extension cumulative v15.7 — Lots 145–147

INTROSPECTIO, METAHEURISTICA, AUTOCORRECTIO : comparaison des objectifs de prévision, sélection fixe historique et évaluation sur huit scénarios inédits, révisions traçables des affirmations. Voir les guides FR/EN et `examples/lot147/REPORT.json`. Pas de modification autonome du code.

## Extension cumulative v16.0 — Lots 148 à 150 — EPISTEMOLOGIA COMPUTATIONALIS

- [CRITICA INTERNA](critica_interna/README.md) / [EN](critica_interna/README_EN.md) : contrôle des trois révisions du lot 147, score de Brier exact.
- [CRITICA EXTERNA](critica_externa/README.md) / [EN](critica_externa/README_EN.md) : huit courbes thermiques synthétiques, quatre méthodes fixes, séparation ajustement/test.
- [EPISTEMOLOGIA COMPUTATIONALIS](epistemologia_computationalis/README.md) / [EN](epistemologia_computationalis/README_EN.md) : quatre affirmations prédéfinies, statuts et témoins exacts, raccord NIDUS/TERRIL. Aucun code historique changé.

Rejeu : `python -m epistemologia_computationalis.campaign`. Tests spécifiques : `python -m unittest discover -s tests -p test_epistemologia150_campaign.py -v`. Les modèles sont synthétiques, les résultats ne constituent pas une validation physique ni un système autonome de découverte scientifique. Le manifeste ne constitue pas une signature.

## Extension cumulative v16.3 — Lots 151–153

PRAXIS SCIENTIFICA : [PRAXIS](praxis/README.md), [METROLOGIA II](metrologia_ii/README.md), [MATURITAS TECHNOLOGICA](maturitas_technologica/README.md). Banc synthétique de réduction des déperditions thermiques, analyse de VAN/ROI/DSCR et incertitudes instrumentales propagées. Registre juridique de textes candidats et dossier d'exigences distinctes. Aucune certification, offre de crédit ou validation physique. [Dossier de décision](examples/lot153/DECISION_BRIEF.md). Rejeu : `python -m maturitas_technologica.campaign`.

## v16.6 — REALISATIO TECHNOLOGICA (154–156)
- LEX TECHNOLOGICA : registre EU/France limité au banc civil, sources et pièces manquantes, aucune conformité automatique.
- CAPITALIS : 72 échéanciers exacts de financement et de trésorerie, réserve minimale annuelle, VAN et DSCR.
- UTILITAS : 54 bilans carbone partiels hypothétiques, front de Pareto central et rejeu NIDUS. Aucun classement global, aucune action financière ou juridique.
- Guides FR/EN et benchmarks dans `lex_technologica/`, `capitalis/`, `utilitas/`. Dossier dans `examples/lot156/`.


## Extension cumulative v16.9 — Lots 157–159

CATENA INDUSTRIALIS, FABRICABILITAS et SCALABILITAS : trois bancs civils fixes, approvisionnement fictif, contrôle dimensionnel et bilan matière, coûts et demande de série. Guides FR/EN et benchmarks dans chaque dossier ; `examples/lot159/REPORT_OFFLINE.json` contient le rapport composite. Les scénarios ne démontrent ni capabilité, ni conformité, ni marché réel. Voir `TEST_REPORT.txt` pour le statut exact des vérifications et `examples/lot159/DECISION_BRIEF.md`.

## Extension cumulative v17.2 — Lots 160 à 162

FLUXUS INDUSTRIALIS, FIDELITAS INDUSTRIALIS et CIRCULARITAS : banc fixe de panneaux isolants sur huit semaines, 36 configurations et 288 bilans. Registres séparés de matière, électricité et trésorerie. La récupération est hypothétiquement qualifiée ; aucun recyclage réel ni économie d’achat démontrés. Les calendriers de maintenance ne prédisent pas la fiabilité. Guides bilingues dans les trois modules, rapport et contrôles dans `examples/lot162/`.

## Extension cumulative v17.5 — Lots 163–165

DURABILITAS, REPARABILITAS et CIRCULUS VITAE : 24 scénarios fictifs de service sur 12 ans, 288 bilans annuels contrôlés par une formulation calendaire directe. Guides FR/EN et benchmarks dans les trois modules. Les hypothèses de durée de vie, prix et compatibilité ne sont pas validées physiquement. Aucun crédit de recyclage. Le rapport de tests distingue exécution actuelle et héritage.

## Lots 166–168 — EVOLUTIO TECHNOLOGICA

MODULARITAS, UPGRADABILITAS et OBSOLESCENTIA : matrice de compatibilité fictive, 120 scénarios de modernisation sur 12 ans, 1 440 bilans vérifiés par échéances, 45 comparaisons à LEGACY. Service physique distinct du service répondant aux exigences. Aucun matériel qualifié. Voir `examples/lot168/DECISION_BRIEF.md`, `examples/lot168/REPORT_OFFLINE.json` et `TEST_REPORT.txt`.


## Lots 169–171 — ARCHITECTURA EVOLUTIVA

DECOMPOSITIO FUNCTIONALIS, RECOMPOSITIO et ARCHITECTURA EVOLUTIVA : trois partitions fixes d’un équipement de ventilation fictif, 84 cas de remplacement et de modernisation, 672 contrôles numériques exacts. Comparaisons par événement et fronts de Pareto ; aucune fréquence de défaillance estimée, qualification matérielle ou optimisation globale de cycle de vie. Guides FR/EN et benchmarks dans les modules, dossier dans `examples/lot171/`. Rejeu : `python -m architectura_evolutiva.campaign`. Voir `TEST_REPORT.txt` pour le statut des tests.

## v18.7 — STABILITAS SYSTEMICA (candidate)
Lots 172–177: interface, dependency, integration, feedback, stability and resilience engines. 15 targeted tests pass; inherited suite and persistent chain not revalidated. `python -m unittest discover -s tests -p test_stabilitas177_campaign.py -v`. Offline report: `examples/lot177/REPORT_OFFLINE.json`. No hardware validation.

## v19.0 — ADAPTATIO SYSTEMICA (candidate)
Lots 178–180 : `observabilitas_systemica`, `diagnostica_systemica`, `adaptatio_systemica`. Noms distincts des modules historiques. Banc fictif de ventilation, 24 états, 96 cas diagnostiques et 384 décisions robustes. Mesures exactes de référence, catalogue fermé, puissance nominale commandée. Pas de validation matérielle. Rapports dans `examples/lot180/`. Les 30 tests ciblés passent ; suite héritée intégrale et persistance non revalidées dans cette livraison.

## v19.3 — AUTONOMIA MATERIALIS (candidate)
Lots 181–183: `prognostica_materialis`, `therapeutica_technica`, `autonomia_materialis`. Usure bornée, interventions fictives, sélection robuste et stocks projetés. Aucune exécution, qualification matérielle ou intégration NIDUS nouvelle. Voir `examples/lot183/` pour les résultats et tests ciblés. Suite héritée intégrale non exécutée.

## v19.6 — Lots 184–186 METROLOGIA EXPERIMENTALIS (candidate)

Extensions indépendantes : `metrologia_experimentalis`, `incertitudo_experimentalis`, `validatio_empirica`. Benchmarks synthétiques, aucune qualification physique. 54 tests ciblés réussis; non-régression intégrale et raccordement NIDUS non exécutés. Voir `examples/lot186/TEST_REPORT.txt`.

## v19.9 — Lots 187–189 : EXPERIMENTATIO AUTOMATA (candidate)

Designatio Experimenti, Laboratorium Automatum et Experimentatio Automata : catalogue synthétique de ventilation, discrimination des hypothèses, acquisition simulée et sélection minimax sous contraintes. Voir les trois guides et `examples/lot189/`. Tests ciblés uniquement ; pas de validation physique ni de raccordement persistant NIDUS pour ces lots. La sélection est gloutonne, pas optimale sur plusieurs étapes.

## v20.2 — Lots 190–192 : GENERATIO TECHNOLOGICA (candidate)

`conceptio_generativa`, `optimizatio_multiobjectiva`, `generatio_technologica`: 54 concepts synthétiques de ventilation, 36 scénarios de sélection, fronts de Pareto, 84 tests ciblés réussis. Voir `examples/lot192/`. Aucune fabrication, qualification physique ou persistance NIDUS nouvelle. Suite historique intégrale non exécutée.

## v20.5 — Lots 193–195 : FABRICATIO INTEGRATA (candidate)

`processus_fabrilis`, `assemblatio`, `fabricatio_integrata`: 42 gammes synthétiques, ordonnancement par station et sélection sur 72 scénarios. 99 tests ciblés réussis. Voir `examples/lot195/`. Aucun pilotage d'équipement, qualification physique ou raccordement NIDUS nouveau. Suite historique intégrale non exécutée.

## v20.8 — Lots 196–198 : SYNCHRONIA FABRILIS (candidate)

`logistica_materialis`, `orchestratio_officinarum`, `synchronia_fabrilis` : registre SQLite local avec réservations atomiques, ordonnancement inter-ateliers et choix de gammes pour deux commandes civiles de ventilation. 36 scénarios, 324 évaluations et 114 tests ciblés réussis. Voir `examples/lot198/`. Aucune fabrication, qualification physique ou persistance NIDUS nouvelle. Les ressources et durées sont fictives. Suite historique intégrale non exécutée.

## v21.1 — Lots 199–201 : INDUSTRIALISATIO SYSTEMICA (candidate)

`scalabilitas_fabrilis` (nom distinct du moteur historique), `capacitas_productiva`, `industrialisatio_systemica`: économie de série, ordonnancement multi-machines et comparaison des extensions de capacité sur deux périodes. 64 scénarios, 8 640 évaluations de quantités, 129 tests ciblés réussis. Voir `examples/lot201/`. Paramètres hypothétiques, aucune qualification physique ou persistance NIDUS nouvelle. Suite historique intégrale non exécutée.

## v21.4 — Lots 202–204 : METABOLISMUS INDUSTRIALIS (candidate)

`circulatio_materiae`, `symbiosis_energetica`, `metabolismus_industrialis`: récupération différée qualifiée, bilans thermiques séparés et optimisation exhaustive sur trois périodes. 16 scénarios, 26 040 plans complets admissibles et 144 tests ciblés réussis. Voir `examples/lot204/`. Paramètres hypothétiques, aucune qualification physique ou persistance NIDUS nouvelle. Suite historique intégrale non exécutée.

## v21.7 — Lots 205–207 : AUTONOMIA SCIENTIFICA (candidate)

`inventio_scientifica`, `circuitus_epistemicus`, `autonomia_scientifica`: lacunes expérimentales, rejeu déterministe, observations externes non vérifiées et coordination des lots 189, 195 et 204. 192 scénarios, 192 rapports rejoués, 160 tests ciblés réussis. Voir `examples/lot207/`. Aucun pilotage physique, promotion épistémique ou raccordement NIDUS nouveau. Suite historique intégrale non exécutée.


## v22.0 — Lots 208–210 : MAGNUM OPUS

Convergence hors ligne, audit du manifeste, guide d’exploitation et raccordement des 36 benchmarks récents à NIDUS. Voir [guide FR](magnum_opus/README.md), [EN](magnum_opus/README_EN.md), [rapport](examples/lot210/REPORT_OFFLINE.json). La clôture architecturale ne vaut pas qualification industrielle. Les limites et les contrôles réellement exécutés sont explicités dans le rapport.
