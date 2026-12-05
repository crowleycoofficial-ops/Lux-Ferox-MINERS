# BIOSPHERA — lot 20 (v2.9)

An abstract computational ecology prototype, with no real organisms, graphics engine or biological process. Two material-token guilds represent production and recovery functions. Niches are fixed roles, not evolving species. The rules do not describe real kinetics.

## Model

The four stocks `nutrient`, `producer`, `recycler`, `detritus` are integer tokens, with one token per population unit. The `energy` budget is a bookkeeping convention, not joules. At each tick, turnover of ceiling(population/10) returns to detritus; an optional shock transfers a fraction of survivors into detritus. Activities only consume beginning-of-tick stocks, subject to surviving populations: producer growth, recycler growth, then recovery (deterministic priority). Each activity costs one nominal unit. Recovery converts detritus into nutrient without creating matter. Absent guilds cannot grow spontaneously. The sum of the four stocks and the sum of remaining + spent budget are invariant.

## Reproduction

From the package root, with earlier lot dependencies installed:

```sh
python -m biosphera compare examples/lot20/request.json
python -m biosphera demo work/biosphera
python -m biosphera verify work/biosphera/bio.sqlite3
python -m unittest discover -s tests -p test_biosphera.py -v
```

Use a fresh directory for `demo`. The benchmark includes five branches: control and recycling at 600 and 1200 nominal units, plus unshocked recycling at 600. Each pair changes only the recycling switch. NIDUS compute units (one per tick) are separate from the simulated budget. Replay recomputes the model for verification; it charges no new logical units but uses actual CPU time. Reports and residues are content-addressed and attached to NIDUS states through `BioWorld`, which inherits `EcoWorld`. Residues remain available for review; there is no automated historical TERRIL consumer.

## Limits

Final population and summed population across ticks are distinct observables, not biological value or fitness measures. Recovery may reduce final population when it consumes scarce budget. Fictional parameters, deterministic results, no real biosphere generalization. No chemical autocatalysis, genetics, organism optimization, spatial ecology, evolving niches, active homeostasis or experimental biology. Shock is an abstract accounting transfer. No physical validation, LLM, external API or deployment. At most 128 ticks per report. Historical technical files are byte-preserved; the SHA-256 manifest excludes its own digest and is unsigned.
