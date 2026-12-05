# Lot 76 — FIDELITAS (v8.5)

Three representations of the passive discrete system from lot 38, compared in lot 73: two local temperatures, weighted mean and gap (two variables), mean alone (one variable). Capacities 2 and 3 J/K; 1 s step; 24 transitions; 8 configurations. The mean m=(2x+3y)/5 and gap d=x-y evolve independently: m'=u m, d'=v d, where u=1-a and v=u-5g/6. Reconstruction x=m+3d/5, y=m-2d/5. The reference uses exact rational local iteration. All 200 reference states match the modal formulation exactly. Mean preserves excess energy but can incur 12 K local error. This is not validation of a continuous physical model.

From repository root: `python -m oeconomia_computationalis.campaign`. Results: `BENCHMARK_OFFLINE.json`.
