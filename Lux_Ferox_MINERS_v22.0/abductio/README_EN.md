# 127 — ABDUCTIO

Compares four explicit explanations of the commutation defect on 211 historical graphs. Code names: zero, legacy, pooled, pairwise. Pooled distributes total external degree equally among destinations. Reference directly evaluates PA−BP with A=I−L/8, P block averaging, S constant lifting, B=PAS. Exact Fraction arithmetic.

Run from the root: `python -m praedictio.campaign`. Tests: `python -m unittest discover -s tests -p test_abductio129_campaign.py -v`. The deterministic report and three residues are persisted in NIDUS. No autonomous discovery, performance measurement or physical validation.

## Analytic justification

For vertex j in block b, let h_a = |C_a|, d[j,a] count neighbours in C_a, and c[j,a] = d[j,a] - mean_{i in C_b} d[i,a] when a != b; set c[j,b]=0. When a != b, entry (a,j) of PA is d[j,a]/(8h_a), whereas the entry of BP is mean_{i in C_b} d[i,a]/(8h_a). When a=b, internal edges cancel in the column sum of the Laplacian over the block; the identity terms cancel in PA-BP. The defect is thus -sum_{b' != a} c[j,b']/(8h_a) for j in C_a and c[j,a]/(8h_a) otherwise. Commutation is equivalent to c[j,a]=0 for every external destination. The induced infinity norm is the largest absolute row sum; signs of a maximizing row provide an exact witness in the unit box. This is a one-step discrete result, not a cumulative-error bound or physical validation.
