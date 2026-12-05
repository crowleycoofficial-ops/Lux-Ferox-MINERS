# 41 — MORPHOSTASIS (v5.0)

Lot 40 detects linear growth not bounded by the model; lot 41 adds only the mathematical term -u³ to the first field. At T=40, compare six nonlinear profiles, a linear mixed control, and an equal-diffusion mixed control. Modes 2 and 3 approach stationary states on the tested horizon; the mixed profile is still evolving. Translating four of 24 cells reproduces the final trajectory after inverse translation. The much weaker mode 4 motivates lot 42. The dominant field mode is a numerical argmax, not evidence of a pattern when amplitudes are negligible. No general stability proof or chemical/biological model.

Offline execution from project root (NumPy, SciPy already listed dependencies):
```sh
python -m morphostasis examples/lot41/request.json
python -m morphostasis.demo
python -m unittest discover -s tests -p test_spatial_campaign.py -v
```

Reports are stored in NIDUS by digest; replay compares results, immediate reuse checks stored content without recomputation. All units are dimensionless. No network access, hardware integration or physical validation. Bitwise cross-platform numerical reproducibility is not guaranteed. NIDUS costs are accounting tokens, not joules or CPU seconds.
