# Lot 133 — QUAESTIO OPTIMA (v14.3)

Four finite models from lot 132, uniform prior. X0/X1 observe Y after clamping X; Y0/Y1 observe X after clamping Y. Each result is binary. Outcome probabilities and posterior weights use exact fractions; entropy uses floating-point logarithms. Passive observation yields zero information because all four joint laws coincide. A single X observation gives 0.04879494 bits; Y gives 0.03587988 bits. Nominal costs 1 and 2 are not CPU or energy measurements.

Run from the root: `python -c "from quaestio_optima.engine import run; print(run())"`. See BENCHMARK_OFFLINE.json.
