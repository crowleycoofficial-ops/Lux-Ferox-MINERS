# EXPERIMENTUM CRUCIS — lot 99

Compares 36 synthetic cases (30 historical, six new on path 7 and ring 8). Refutes two invariant-sufficiency hypotheses; telescoping-only selection matches all 30 historical multi-bound results. 190 versus 288 operator applications, 36/36 within 0.25 K. Timing covers 30 historical cases and includes selection; spectral constants cache is warm.

```sh
python -m experimentum_crucis.campaign
python -m unittest discover -s tests -p test_crucis_campaign.py -v
```

Offline demonstration only; no physical validation, energy measurement or network. Timings are excluded from deterministic replay.
