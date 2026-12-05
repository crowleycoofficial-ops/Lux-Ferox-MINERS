# EMERGENTIA — Lot 39 / v4.8

Fixed offline dimensionless normal-form lab. From the repository root:

```sh
python -m emergentia examples/lot39/request.json
python -m emergentia.demo
python -m unittest discover -s tests -p test_emergentia.py -v
```

The first command produces a JSON report. The second runs and verifies persistence in a temporary NIDUS database; its output is the delivered benchmark. Hashes identify content; they are not signatures.

## Models
Scalar supercritical pitchfork: x'=mu*x-x³. Planar field: x'=(mu-r²)x-omega*y, y'=(mu-r²)y+omega*x, r²=x²+y². For nonzero radius, r'=mu*r-r³ and theta'=omega. The analytic radial solution is r0*exp(mu*t)/sqrt(1+r0²*expm1(2*mu*t)/mu), or r0/sqrt(1+2*r0²*t) for mu=0. The origin is invariant. Classical RK4 (step 0.05, 400 transitions, duration 20); analytic floating-point reference checked at every step with Euclidean error tolerance 2e-6. Histories store samples every unit of time. Asymptotic classifications follow the specified equations, not finite-time trajectories alone.

## Results
Nine scalar cases (mu=-1,0,1 and x0=-0.25,0,0.25), six planar cases (mu=-1,0,1 and omega=0,1 starting at (0.25,0)), plus a planar invariant-origin control (mu=1,omega=1). For positive scalar initial state, final radii are 4.99904e-10, 0.133630621 and nearly 1. At mu=1,omega=1, the planar final radius is 0.999999802 and 3.183098749 turns are observed. At omega=0 the unit circle is a set of equilibria, not a periodic orbit. At mu=0 decay is algebraic; zero remains asymptotically stable despite the zero linear derivative. The exactly zero initial state stays zero even when unstable. Maximum observed reference error 7.33604e-7 over 6416 comparisons; 6400 transitions, 336 stored samples.

## Integration and limits
EmergentiaWorld extends SynthesisWorld. One report and three residue records are persisted, with replay verification and idempotent reuse. Replay is not independent physical replication; nominal budget units are not measured time or energy. Fixed examples only; no automatic bifurcation discovery, spatial pattern formation, stochastic forcing, chaos, physical energy balance, cognitive emergence measurement, thermal solver coupling or deployment. The analytic reference uses floating-point arithmetic, not certified interval bounds. The abstract oscillation is not a physical energy source. Tests cover symmetry, equilibria, analytic agreement, RK4 convergence, persistence and stale branch rejection.
