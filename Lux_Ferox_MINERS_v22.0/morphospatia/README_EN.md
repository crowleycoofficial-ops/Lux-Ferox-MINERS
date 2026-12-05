# 40 — MORPHOSPATIA (v4.9)

Two abstract fields u,v on a periodic ring of length 2π. Reaction matrix A=[[1,-2],[2,-3]], diffusion diag(0.05,1) or diag(0.05,0.05). 24 cells, RK4, dt=0.02, T=20. The centered Laplacian is diagonal in Fourier space; q_k=4 sin²(π k/n)/(2π/n)². The reference uses the matrix exponential of each mode of the **same semi-discrete model**. Eight simulations compare four initial profiles and two diffusivities. Mode 4 detected on 24 cells requires refinement (lot 42). No saturation in the linear model.

Offline execution from project root (NumPy, SciPy already listed dependencies):
```sh
python -m morphospatia examples/lot40/request.json
python -m morphospatia.demo
python -m unittest discover -s tests -p test_spatial_campaign.py -v
```

Reports are stored in NIDUS by digest; replay compares results, immediate reuse checks stored content without recomputation. All units are dimensionless. No network access, hardware integration or physical validation. Bitwise cross-platform numerical reproducibility is not guaranteed. NIDUS costs are accounting tokens, not joules or CPU seconds.
