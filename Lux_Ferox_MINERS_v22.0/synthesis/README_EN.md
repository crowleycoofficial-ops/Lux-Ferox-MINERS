# SYNTHESIS — lot 38 / MINERS v4.7

Fixed offline composition lab for two ideal passive thermal cells. It combines internal heat exchange and cooling to a common ambient. No external code or arbitrary model composition.

## Run

From the project root using the previous lots' Python environment:

```sh
python -m synthesis examples/lot38/request.json
python -m synthesis.demo
python -m unittest discover -s tests -p test_synthesis.py -v
```

Only input: `{"suite":"fixed_passive_v1"}`. The `synthesis.report.v1` report contains interface contracts, eight simulation histories, metrics and residues. Exact quantities are serialized as rational strings; final floating-point metrics are summaries.

## Model and verification

Two fixed heat capacities C_A=2 and C_B=3 J/K; excess temperatures y above a 293 K ambient. Time step h=1 s, duration 24 s. Internal conductance g=0 or 1/4 W/K; ambient cooling rate a=0 or 1/8 s^-1 (ambient conductances a*C_i). Two initial profiles (20,0) and (8,8) K both contain 40 J of excess energy.

At each step q=h*g*(y_A-y_B), L_i=h*a*C_i*y_i. Simultaneous energy changes are -q-L_A and q-L_B. Internal heat is recorded once as a signed flux. Excess energy in cells plus cumulative heat delivered to ambient is exactly conserved. Port checks compare a fixed heat-energy contract (J, clock, reference and direction), not real industrial feasibility.

Independent exact discrete solution: weighted mean m=(C_A*y_A+C_B*y_B)/(C_A+C_B), gap d=y_A-y_B. Their step factors are 1-h*a and 1-h*(a+g*(1/C_A+1/C_B)). All 200 states are compared exactly to these modes. FORMALIS supplies the normalized scalar equation provenance; ANALOGIA actually invokes HEURISTICA's exponential solution for the continuous counterpart, treating constant modes separately. The final difference includes discretization and rounding, not a balance error.

## Results (gradient, 24 s)

| Case | Final energy (J) | A/B gap (K) | Max final error vs continuous (K) |
|---|---:|---:|---:|
| Isolated | 40 | 20 | 0 |
| Coupled | 40 | 0.0734593 | 0.0367798 |
| Ambient only | 1.6227562 | 0.8113781 | 0.1843633 |
| Composite | 1.6227562 | 0.0011881 | 0.0770580 |

The composite does not remove more heat than ambient-only cooling in this lab: the equal ambient cooling rates decouple the weighted mean from internal exchange. The coupling affects the differential mode. Uniform profiles remain uniform. All 192 transitions and 200 states satisfy exact balances; four negative interface controls are rejected (unit, clock, direction, reference). Floating-point continuous reconstruction can produce cancellation residue on the order of 1e-16 K near zero.

## Persistence and limitations

`SynthesisWorld` extends `AnalogiaWorld`. The common report is content-addressed, with incompatible ports, discretization differences and scope stored in TERRIL. Nominal budget cost is one unit, not CPU time. Replay recomputes and compares the report. The lab is offline, fixed and synthetic. No automatic composition, general theorem proving, physical validation, industrial deployment, or general claim about emergence. Exact modal reduction applies to this linear model with ambient conductances proportional to capacities. The continuous and discrete models are distinct. Interface checks alone cannot establish full physical compatibility.
