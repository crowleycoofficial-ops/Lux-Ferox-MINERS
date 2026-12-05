# MULTISCALA — lot 32 (v4.1)

Offline coarse-graining laboratory for the passive MORPHODYNAMICA thermal model. Micro/meso/macro refer only to 9, 3 and 1 numerical cells or groups, not real atomic length scales.

From the package root, with the existing dependencies:

```sh
python -m multiscala examples/lot32/request.json
python -m multiscala.demo
python -m unittest discover -s tests -p test_multiscala.py -v
```

Each cell has heat capacity 1 J/K, each edge conductance 1/8 W/K, time step 1 s. Groups are singletons, contiguous triplets or a single group. Group capacity is its size; intergroup conductance is the sum of crossing edges. The group update assumes uniform temperature inside each group. Its rational operator is convex and preserves the capacity-weighted excess energy. Exact closure requires every cell in a group to have identical counts of links to each other group. Even with exact mean evolution, constant local reconstruction may lose detail.

The fine MORPHODYNAMICA report is actually computed, embedded and hashed. Mean and local reconstruction errors are evaluated at all 33 states including the initial state. Fractions use string pairs [numerator, denominator]. The illustrative 0.1 K threshold is not an industrial specification. NIDUS stores closure and tolerance failures as residues and retains the complete fine reference. The demo runs and replays 24 branches (4 topologies, 2 profiles, 3 scales).

Dense matrix multiplication term counts (81, 9, 1) are theoretical, not measured speed or electricity. Fine reference computation and storage remain necessary for this benchmark; no end-to-end savings are claimed. NIDUS charges 32 nominal units. Reuse verifies by recomputation. No atomistic model, 3D materials homogenization, general renormalization, adaptive scale selection, real industrial coupling or physical validation. Fixed partitions and parameters only. No deployment.
