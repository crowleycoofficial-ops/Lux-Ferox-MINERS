# PERTINENTIA — lot 70 / v7.9 (FR)

Partition exacte des 162 états thermiques synthétiques par signatures d’observation. Entropie en bits sous prior uniforme, information conditionnelle et marges. La copie déterministe a un apport nul. Une lecture bruitée indépendante n’est pas assimilée à une copie. Le plafond de 153 signatures correspond à 144 états isolés et neuf paires uniformes.

```sh
python -m quorum_dynamica.campaign
python -m unittest discover -s tests -p test_quorum_dynamics.py -v
```

Benchmark: `BENCHMARK_OFFLINE.json`.
