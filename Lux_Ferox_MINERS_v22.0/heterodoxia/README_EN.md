# HETERODOXIA — lot 112

Finite simple undirected graphs on 4 or 6 vertices, two equal blocks. All 64 labeled four-vertex graphs are enumerated. For six vertices, at most eight graphs per edge count are sampled using Random(114), before quotienting by internal permutations and block exchange. Not uniform over classes. P averages blocks, S lifts them, A=I-L/8, B=PAS. PA-BP is evaluated exactly. For column j in the first block, the first row of PL equals cross-degree(j)/h and the second is its negative; signs reverse in the other block. BP has constant columns inside each block; PA=BP iff cross-degrees are constant within each block. This analytic argument is separate from checking 108 examples. Three false hypotheses are refuted with witnesses.

```sh
python -m ignis_scientificus.campaign
python -m unittest discover -s tests -p test_ignis114_campaign.py -v
```
