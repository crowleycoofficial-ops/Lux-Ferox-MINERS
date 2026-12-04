# MAGNUM OPUS — lot 210 — operating guide

Extract to a working directory. Use Linux, Python 3.10+, a virtual environment and persistent storage outside the audited distribution. See `examples/lot210/REPORT_OFFLINE.json` for the tested environment. Consult the inherited module guides for optional dependencies and licensing.

```sh
python -m venv ../miners-venv
source ../miners-venv/bin/activate
python -m pip install -r requirements.txt -r virtual_labs/requirements.txt
python -m magnum_opus audit
python -m magnum_opus replay
python -m unittest discover -s tests -v
python -m magnum_opus demo ../magnum-demo.db
python -m magnum_opus verify ../magnum-demo.db
python -m magnum_opus resume ../magnum-demo.db
```

The demo requires a new DB and reconstructs the chain from ACTUM to lot 177, then stores 36 benchmark objects. Resume requires a valid existing lot-177 or lot-208 state; it does not migrate earlier states. Structural-only verification is not full semantic replay. Keep work databases and logs outside the package. Back up persistent data, control access, and verify after recovery.

Mining: consult `mining/README_EN.md`, `deep_mining/README_EN.md`, `industrial_mining/README_EN.md` and the acquisition modules' CLI help. Network access is opt-in and not certified by this release. The fifteen skills are preserved instructions, not installed autonomous agents. Acquisition metadata is not evidence; use `shared/PROTOCOL.md` and `registry.py` with explicit provenance and epistemic status. External observations remain unverified until justified independently.

From science to fabrication: the lot-207 engine calls the earlier experimental, fabrication and industrial-metabolism models. The civil ventilation catalogue is synthetic and finite. Plans require physical validation, independent metrology, compatible equipment and appropriate protections before any real execution. No physical commands, automated deployment or universal hypothesis generation are provided. TERRIL residues are not assumed to be recoverable resources.

The planned architecture of 210 lots is complete; industrial qualification, production network deployment and real instrument integration remain open. See actual test logs and limitations in `examples/lot210/`.
