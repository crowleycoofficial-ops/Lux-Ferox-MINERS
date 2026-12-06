"""PERFECTIO: generate and replay a fully synthetic public demonstration."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from operations.hermeneutica import digest as text_digest
from operations.synthesis import audit, canonical_bytes, digest, require

ROOT=Path(__file__).resolve().parents[1]
def fixture():
    # Static synthetic template; no network or private input.
    x=json.loads((ROOT/"operations"/"examples"/"perfectio-demo.json").read_text(encoding="utf-8"))
    for s in x["hermeneutica"]["snapshots"]:s["sha256"]=text_digest(s["text"])
    return x
def check(report):
    require(len(report["coverage"])==7 and all(x["state"]=="evaluated" for x in report["coverage"].values()),"Full demo coverage required")
    require(report["review_status"]=="human-review-required","Review required")
    checks={"propagation":"certainty-increase-review","hermeneutica":"certainty-increase-review","laboratory":"uncertainty-unknown","hypothesis_review":"inconclusive-result"}
    for module,flag in checks.items():
        require(report["review_queues"][module].get(flag)==1,"Expected review flag: "+module+"/"+flag)
    require(report["review_queues"]["hypothesis_review"].get("untested-hypotheses")==1,"Untested hypothesis must be visible")
    require(report["coverage"]["correlation"]["records"]==1,"Expected one source pair")
def replay():
    data=fixture();expected=audit(data);check(expected)
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"input.json";path.write_bytes(canonical_bytes(data))
        runs=[]
        for seed in ("1","41"):
            env=dict(os.environ,PYTHONHASHSEED=seed)
            result=subprocess.run([sys.executable,"-m","operations.synthesis",str(path)],cwd=ROOT,env=env,capture_output=True,check=True,timeout=30)
            runs.append(result.stdout)
        require(runs[0]==runs[1],"Non-deterministic CLI output")
        require(json.loads(runs[0])==expected,"CLI and API disagree")
    return dict(schema="lf.skywatch.perfectio.v1",fixture="synthetic-only",checks="passed",replay_runs=2,
                modules=len(expected["coverage"]),input_sha256=digest(data),report_sha256=digest(expected),
                report=expected,scope="Synthetic structural validation only; not scientific findings, public permission verification or production deployment.")
def main():
    if len(sys.argv)!=2:raise SystemExit("Usage: python -m operations.perfectio OUTPUT_DIRECTORY")
    target=Path(sys.argv[1]);target.mkdir(parents=True,exist_ok=True)
    data=fixture();report=replay()
    for name,value in (("synthetic-input.json",data),("perfectio-report.json",report)):
        path=target/name;tmp=target/(name+".tmp")
        tmp.write_text(json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8");tmp.replace(path)
    print("PERFECTIO_PASS",report["modules"],report["replay_runs"],report["report_sha256"])
if __name__=="__main__":main()
