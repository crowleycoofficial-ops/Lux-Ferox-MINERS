# HETERODOXIA — lot 112

Corpus fini de graphes simples non orientés à 4 ou 6 sommets, deux blocs égaux. À 4 sommets, les 64 graphes étiquetés sont énumérés. À 6 sommets, au plus 8 graphes par nombre d’arêtes sont échantillonnés avec Random(114), avant quotient par permutations internes et échange des blocs. Ce n’est pas un échantillon uniforme des classes. P est la moyenne des blocs, S leur relèvement, A=I-L/8, B=PAS. Le défaut PA-BP est calculé exactement. Pour une colonne j du premier bloc, la première ligne de PL vaut d_cross(j)/h, la deuxième son opposé (h=taille du bloc) ; signes inverses dans le second bloc. BP est constant par bloc pour chaque ligne, donc PA=BP ssi les degrés entre blocs sont constants à l’intérieur de chaque bloc. Cette justification analytique est distincte du contrôle de 108 exemples. Trois hypothèses fausses sont réfutées avec témoins.

```sh
python -m ignis_scientificus.campaign
python -m unittest discover -s tests -p test_ignis114_campaign.py -v
```
