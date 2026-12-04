# 146 — METAHEURISTICA

Fixed selection by mean Brier score over twelve historical scenarios, evaluated on eight distinct scenarios. Four symmetric families: stable at 60%, double reversal at 85%, double reversal at 60%, late change at 75%. All 256 sequences are weighted exactly per scenario. All models assume 75% reliability. The per-case oracle is a retrospective diagnostic, not a deployable selector.

## Reproduction

From the repository root: `python -m autocorrectio.campaign`; `python -m unittest discover -s tests -p test_reflexiva147_campaign.py -v`. JSON scores are fraction strings. Finite synthetic benchmark, no human validation, autonomous code changes or energy measurement.
