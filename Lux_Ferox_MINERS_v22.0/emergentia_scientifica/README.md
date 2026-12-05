# EMERGENTIA SCIENTIFICA — Lot 102

Sur chaque composante connexe, centrer v par sa moyenne mu. Si L(v-mu)=lambda(v-mu) exactement, la solution discrète vaut mu+(1-lambda/8)^8(v-mu). La vérification utilise une application du Laplacien et des fractions rationnelles. Sinon, le préfixe est réutilisé par la méthode télescopique du lot 99. Sur 36 configurations héritées : 17 cas modaux exacts (12 uniformes et 5 non uniformes), 19 cas télescopiques, 145 applications contre 190 et 288. Les 36 résultats respectent la tolérance 1/4 K. Cette déduction est explicitement construite, pas découverte par un agent. Elle ne s’étend pas à tous les états, ne constitue pas une preuve par Lean/Rocq et ne valide pas un système physique. TIMING.json contient des mesures locales hors rejeu.

```sh
python -m emergentia_scientifica.campaign
python -m unittest discover -s tests -p test_synthesis102_campaign.py -v
```
