# COMPLEMENTARITAS — lot 63 (v7.2)

Combine signatures from lot 62. Adding cardinality to autocorrelation changes nothing: 28 signatures. Adding the largest circular gap or the gap multiset distinguishes all 29 catalogue classes. The homometric motifs have maximum gaps of 6 for (0,1,4,6) and 5 for (0,1,3,7). One exact measurement distinguishes them. With absolute measurement error bounded by one position, readings 5 and 6 remain compatible with both classes. No probabilistic noise model or general sensor selection.

`python -m complementaritas.campaign` executes the three benches, creates a temporary NIDUS world, stores the report, checks idempotence and replay. Fixed suite `fixed_inverse_v1`, logical cost 1 (not an energy or CPU measurement). Report and four residues are content-addressed; replay recomputes results. `examples/lot63/REPORT.json` contains the demo. Specific tests: `python -m unittest discover -s tests -p test_inverse_campaign.py -v`.

Scope: abstract decorative geometry, 4 points on 12 positions, dihedral equivalence, synthetic data without physical or historical validation. Uniqueness does not extend to larger catalogues. No reconstruction of actual archaeological images or external acquisition.
