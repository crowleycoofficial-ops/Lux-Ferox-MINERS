# 105 — DEMONSTRATIO

Checks 15 relations and polynomial remainders by independent long division, all 42 outputs against the direct solver, and five invariants. 133 applications versus 336, including 96 versus 288 on 36 historical cases. Recognition CPU cost exceeds the direct solver on this benchmark. Separate deterministic NIDUS report and timing.

Run from root: `python -m demonstratio.campaign`; tests: `python -m unittest discover -s tests -p test_composita105_campaign.py -v`. Offline benchmark; no physical validation or Lean/Rocq proof.
