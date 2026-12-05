# 129 — PRAEDICTIO

Holdout: 64 labelled graphs on (2,3) (exhaustive cross-edge masks), 128 on (2,2,2), 128 on (1,2,3), 64 on (4,4). The last three are deterministic samples without repeated masks, including empty and complete cross-edge masks. No internal edges in the holdout. Isomorphic relabellings are not removed. Tests compare full defect matrices and induced infinity norms.

Run from the root: `python -m praedictio.campaign`. Tests: `python -m unittest discover -s tests -p test_abductio129_campaign.py -v`. The deterministic report and three residues are persisted in NIDUS. No autonomous discovery, performance measurement or physical validation.
