# 94 — CERTITUDO NUMERICA

Trois bornes rationnelles exactes sur l’erreur par rapport à la référence discrète de huit pas. 10 graphes fixes et 3 profils, 78 couples admissibles. Les pas m=2,4,8 ne sont admis que si m >= degré maximal. La borne télescopique est (8-m)/(16m) fois la norme infinie de L²v. Les bornes spectrales reposent sur les enveloppes de Bernstein du résidu et du quotient par z², avec 32 sous-intervalles par intervalle spectral. Les normes euclidiennes sont calculées par composante connexe, au carré, pour éviter les arrondis. Aucun nouveau certificat admissible par rapport à la borne télescopique.

Banc thermique synthétique, capacités égales, conductances fixes, sans validation physique ni mesure énergétique.

`python -m resolutio_multiscala.campaign`

`python -m resolutio_multiscala.timing`

`python -m unittest discover -s tests -p test_resolution_campaign.py -v`
