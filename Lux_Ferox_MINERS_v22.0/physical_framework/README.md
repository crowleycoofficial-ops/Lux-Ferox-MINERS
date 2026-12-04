# Lot 17 — NOMOS, SCALA & NEXUS (v2.6)

Extension additive du noyau headless NIDUS FEROX. Deux modèles locaux bornés, pas de pilotage matériel ni d'exécution de code fourni par les utilisateurs. Les modèles précédents restent disponibles par `PhysicalWorld.run`; les nouveaux par `run_physical`. Les deux utilisent les mêmes états, budgets, reçus, branches et TERRIL. Aucun nouveau skill.

## Reproduction
Depuis la racine du paquet, avec les dépendances des laboratoires virtuels installées :

```sh
python -m pip install -r requirements.txt -r virtual_labs/requirements.txt
python -m physical_framework.demo
python -m physical_framework --db work/world.db init
# Remplacer STATE par l'identifiant retourné par init (ou head).
python -m physical_framework --db work/world.db run examples/lot17/jobs.json --expected STATE
python -m physical_framework --db work/world.db verify
python -m unittest discover -s tests -p test_physical_framework.py -v
```

`catalog`, `head --branch main`, `fork NAME STATE` et `inspect ID` permettent la lecture et la bifurcation. Le lot 16 reste compatible avec la même base. Les expériences identiques dans une branche sont réutilisées. Les divergences et erreurs d'exécution sont conservées; les entrées invalides sont refusées avant calcul. Coûts forfaitaires, pas des joules. Parallélisme local borné à 4 threads, 16 jobs par appel; pas de scheduler distribué.

## AXIOM / NOMOS
Modèle concentré d'un espace intérieur civil : température uniforme T, masse de vapeur m, masse totale d'eau M, capacité thermique C constante. G = A*k_eff/e, ou 0 pour le cas adiabatique. L = 2.45e6 J/kg fixé à titre illustratif. m_eq(T) = clamp(M/2 + 0.015*M*(T-25),0,M). Ce dernier terme est une hypothèse synthétique, pas une loi d'humidité relative ni un isotherme mesuré.

## SCALA / NEXUS / CHRONOS
La conductivité homogénéisée du stratifié idéal (série : moyenne harmonique, parallèle : arithmétique pondérée) est comparée au solveur 2D hérité puis transmise au modèle global. Ce transfert est un exemple de changement d'échelle unidirectionnel, non une homogénéisation générale. Les équations couplées sont dm/dt=(m_eq(T)-m)/tau, C*dT/dt=G*(Ta-T)-L*dm/dt et dQ/dt=G*(Ta-T). L'intégration simultanée emploie SciPy solve_ivp avec un pas maximal borné, deux tolérances, 101 instants communs. Pas d'horloge globale multi-solveurs.

## CONSERVATIO / VERITAS
Résidu énergétique C*(T-T0)+L*(m-m0)-Q, écart maximal entre les deux intégrations, contrôle du domaine et comparaison à la solution analytique dans le cas fermé linéaire. La masse liquide est définie par M-m : le bilan d'eau nul est donc une identité de construction, pas un contrôle indépendant. L'énergie est aussi une invariant du modèle et de ses équations; le faible résidu ne valide pas les hypothèses constitutives. La comparaison de tolérances n'est pas une borne rigoureuse d'erreur globale.

## CALIBRATIO
Ajustement borné de G dans le modèle de refroidissement sec T(t)=Ta+(T0-Ta)*exp(-G*t/C). C, T0 et Ta connus. Les premiers échantillons sont utilisés pour l'ajustement, les derniers uniquement pour le contrôle. Seuils illustratifs 0.1 K et 0.2 K, non normatifs. Une série synthétique propre et une série dont les derniers points sont décalés de +1 K testent le rejet. Pas de calibration du modèle hygrique, ni mesure réelle, ni intervalle statistique.

## Limites
Données synthétiques; aucune validation physique. Pas de CFD, FEM multiphysique général, humidité relative, diffusion spatiale d'eau, rayonnement, convection détaillée, pont thermique, calibration expérimentale, jumeau physique ou nouveau solveur externe. Pas de réinjection automatique STOCKPILE; TERRIL local de NIDUS, raccordement historique incomplet. Les fichiers hérités sont inchangés hors documentation générale, rapport de tests et manifeste. Le manifeste contrôle l'intégrité, pas l'authenticité.
