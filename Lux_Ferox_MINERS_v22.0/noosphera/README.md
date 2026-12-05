# NOOSPHERA — lot 21, v3.0

Prototype de coordination scientifique computationnelle sans rendu. Le banc fixe comporte 12 configurations synthétiques de panneaux isolants, chacune avec deux résolutions de maillage (24 tâches, 12 dépendances). Les observations proviennent réellement de `thermal.panel.v1` (lot 16), avec contrôle analytique et comparaison coarse/fine. Un échec numérique empêche le déblocage de la tâche dépendante. Le graphe, les paramètres et les résultats sont conservés sans validation physique.

## Comparaison

Quatre politiques : `central` (choix global sans doublons), `random` (choix uniforme à partir du même état au début du cycle), `stigmergic` (choix pondéré par les traces et une préférence de niche, avec 20 % d'exploration uniforme), `stigmergic_claim` (mêmes règles et exclusion des tâches déjà réservées pendant le cycle). Le dernier cas simule des réservations séquentielles, pas un protocole distribué ou des agents réellement concurrents. Les traces décroissent à 85 % par cycle ; une tâche réussie renforce ses dépendantes de 120, plafond 1000. Plancher de poids 10. Les observations demeurent après extinction de la trace. Les traces décrivent des besoins et non une vérité scientifique.

Budget : un jeton de proposition, y compris en cas de collision ; un seul appel au solveur par tâche et par expérience. Les jetons ne représentent ni des secondes CPU, ni des joules. Les coûts de coordination, d'accès réseau et de synchronisation sont exclus. Les politiques comparent une architecture avec réservations et deux politiques sans réservation : ce n'est pas une isolation parfaite de l'effet de la hiérarchie. Les quatre politiques partagent les mêmes paramètres et le même catalogue. Le benchmark utilise 10 graines appariées (0–9), budget 24, 4 unités logiques et 12 cycles maximum. La branche persistante de démonstration utilise la graine 42. Aucune conclusion générale sur l'intelligence collective ne découle de cet échantillon.

## Reproduction

Depuis la racine du paquet, avec les dépendances des laboratoires virtuels installées :

```sh
python -m noosphera run examples/lot21/request.json
python -m noosphera compare examples/lot21/request.json --seeds 0 1 2 3 4 5 6 7 8 9
python -m noosphera demo work-lot21
python -m noosphera verify work-lot21/noo.sqlite3
python -m unittest discover -s tests -p test_noosphera.py -v
```

La démonstration exige un répertoire sans base préexistante. Les quatre rapports et les tâches non résolues sont enregistrés dans des branches NIDUS séparées. La vérification contrôle les objets, rejoue les rapports et vérifie les références TERRIL. Le rejeu consomme du CPU même si le débit logique est nul. Aucun LLM, réseau, exécution de code fourni par un agent, commande d'équipement, découverte de modèles arbitraires ou exécution autonome continue. Les exceptions inattendues du solveur interrompent l'expérience ; aucune reprise automatique. Pas de graphe de connaissances général, de nichage évolutif, ni de réinjection STOCKPILE. Les valeurs sont synthétiques, aucune validation physique. Les réservations sont locales au modèle, la persistance SQLite est centralisée.
