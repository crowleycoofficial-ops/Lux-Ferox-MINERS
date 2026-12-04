# SYNAPSE — lot 18 (v2.7)

Local headless scientific interface. The catalogue exposes five inherited NOMOS models. Three executable templates are limited to civil thermal contrasts: laminate orientation, panel thickness and thermal/moisture buffer boundary condition. No LLM, network, hardware or arbitrary code is invoked. PROPOSER, CRITIC and RECORDER are deterministic functions, not independent agents.

## Reproduction
From the repository root in the lot 17 Python environment:

```sh
python -m synapse catalog
python -m synapse.demo
python -m synapse --db work/research.db init
python -m synapse plan examples/lot18/request.json > work/plan.json
python -m synapse --db work/research.db run work/plan.json --expected DIGEST_RETURNED_BY_INIT
python -m synapse --db work/research.db knowledge
python -m synapse --db work/research.db verify
python -m unittest discover -s tests -p test_synapse.py -v
```

The plan is recorded before solver invocation, but existing observations may be reused; this does not establish blinded preregistration. Plan, solver results and assessment use separate transactions. A budget failure can leave the plan registered; after interruption, resume using the current branch head. The inherited cache and budgets are branch-local rather than global. SHA-256 references link the plan, observations, direction and minimum effect threshold. Verification replays verdicts from stored observations, not the numerical solvers.

The contrast is treatment minus control. A direction-adjusted effect >= threshold supports the hypothesis in the model; <= negative threshold contradicts it; intermediate effects are inconclusive. Failed numerical checks are inconclusive. The threshold is not statistical significance. Contradictions and inconclusive results are preserved in the NIDUS TERRIL. There is no automatic STOCKPILE promotion, physical discovery or external causal claim. Three hypotheses reuse the same observations and are not independent replications.
