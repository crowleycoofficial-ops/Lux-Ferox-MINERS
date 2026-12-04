# 95 — SPECTRALIA

Moments spectraux exacts vᵀLv, ||Lv||² et ||L²v||², masse centrée par composante, quotient de Rayleigh lorsque défini. DIAGNOSTICS.json contient la décomposition propre NumPy float64, les poids modaux, la masse des modes lambda > 4, les erreurs de reconstruction et de Parseval. Les diagnostics flottants ne servent pas à certifier ou sélectionner les approximations et sont exclus du rejeu. Les vecteurs propres des espaces dégénérés peuvent changer de base.

Banc thermique synthétique, capacités égales, conductances fixes, sans validation physique ni mesure énergétique.

`python -m resolutio_multiscala.campaign`

`python -m resolutio_multiscala.timing`

`python -m unittest discover -s tests -p test_resolution_campaign.py -v`
