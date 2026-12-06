"""Unified, offline documentary audit with explicit coverage and no truth verdict."""
import hashlib
import json
import math
import sys
from pathlib import Path
from collections import Counter
from operations import claim_audit, chronology, propagation, hermeneutica, correlation, lab_metrology, falsificatio
from operations.claim_audit import require, identifier, nonempty

MAX_BYTES=16*1024*1024
SCHEMA="lf.skywatch.synthesis.v1"
def canonical_bytes(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")
def digest(x):return hashlib.sha256(canonical_bytes(x)).hexdigest()
def pairs_hook(items):
    result={}
    for k,v in items:
        require(k not in result,"Duplicate JSON field")
        result[k]=v
    return result
def load(raw):
    require(len(raw)<=MAX_BYTES,"Input size limit")
    def invalid(x):raise ValueError("Nonfinite JSON number")
    def finite(x):
        n=float(x);require(math.isfinite(n),"Nonfinite JSON number");return n
    return json.loads(raw.decode("utf-8"),object_pairs_hook=pairs_hook,parse_constant=invalid,parse_float=finite)
def envelope(schema,**fields):return dict(schema=schema,**fields)
def audit(data):
    require(isinstance(data,dict) and set(data)=={"schema","case_id","sources","claims","chronology","propagation","hermeneutica","correlation","laboratory","hypothesis_review","limitations"} and data["schema"]==SCHEMA,"Invalid synthesis envelope")
    identifier(data["case_id"])
    require(isinstance(data["limitations"],list) and data["limitations"] and all(map(nonempty,data["limitations"])),"Case limitations required")
    require(isinstance(data["sources"],list) and len(data["sources"])<=10000 and isinstance(data["claims"],list) and len(data["claims"])<=10000,"Source or claim limit")
    require(len(canonical_bytes(data))<=MAX_BYTES,"Input size limit")
    shared=dict(sources=data["sources"],claims=data["claims"])
    out={};coverage={}
    def run(name,module,payload,records):
        report=module.audit(payload)
        out[name]=report
        coverage[name]={"state":"evaluated" if records else "empty","records":records,"report_sha256":digest(report)}
        return report
    def absent(name):coverage[name]={"state":"not-supplied","records":None,"report_sha256":None}
    def fields(name,keys):
        x=data[name]
        if x is None:return None
        require(isinstance(x,dict) and set(x)==set(keys),"Invalid "+name+" section")
        require(all(isinstance(x[k],list) for k in keys),"Expected arrays in "+name)
        return x
    run("claims",claim_audit,envelope("lf.skywatch.claims.v1",**shared),len(data["claims"]))
    ch=fields("chronology",("events","relations"))
    cp=None;pp=None
    if ch is None:absent("chronology")
    else:
        cp=envelope("lf.skywatch.chronology.v1",**shared,**ch)
        run("chronology",chronology,cp,len(ch["events"]))
    pr=fields("propagation",("mentions","transmissions"))
    if pr is None:absent("propagation")
    else:
        require(cp is not None,"Propagation requires chronology section")
        pp=envelope("lf.skywatch.propagation.v1",chronology=cp,**pr)
        run("propagation",propagation,pp,len(pr["mentions"]))
    he=fields("hermeneutica",("snapshots","annotations","proposals"))
    if he is None:absent("hermeneutica")
    else:
        require(pp is not None,"Hermeneutica requires propagation section")
        run("hermeneutica",hermeneutica,envelope("lf.skywatch.hermeneutica.v1",propagation=pp,**he),len(he["annotations"]))
    co=fields("correlation",("dependencies","comparisons"))
    if co is None:absent("correlation")
    else:
        require(pp is not None,"Correlation requires propagation section")
        r=correlation.audit(envelope("lf.skywatch.correlation.v1",propagation=pp,**co))
        out["correlation"]=r
        coverage["correlation"]={"state":"evaluated" if r["pair_count"] else "empty","records":r["pair_count"],"report_sha256":digest(r)}
    lab=fields("laboratory",("measurements",))
    if lab is None:absent("laboratory")
    else:run("laboratory",lab_metrology,envelope("lf.skywatch.lab-metrology.v1",sources=shared["sources"],**lab),len(lab["measurements"]))
    hy=fields("hypothesis_review",("hypotheses","tests","results"))
    if hy is None:absent("hypothesis_review")
    else:run("hypothesis_review",falsificatio,envelope("lf.skywatch.falsificatio.v1",sources=shared["sources"],**hy),len(hy["tests"]))
    # Keep module-local metrics separate: a single observation may trigger
    # several reviews. Never add these into a probability or evidence score.
    queues={}
    for name,r in out.items():
        flags=dict(r.get("review_flags",{}))
        if name=="claims":
            flags={"unknown-origin-citations":sum(x["unknown_origin_citations"] for x in r["records"]),
                   "opposing-origin-overlap":sum(x["opposing_origin_overlap"] for x in r["records"]),
                   "claims-without-citations":sum(x["citations"]==0 for x in r["records"])}
        elif name=="chronology":
            flags={"conflicting-dates":r["date_states"].get("conflicting-dates",0),
                   "unknown-event-dates":r["date_states"].get("unknown",0),
                   "contradicted-order":r["relation_states"].get("contradicted",0),
                   "order-cycle-or-downstream":len(r["cycle_or_downstream_nodes"]),
                   "indirect-reverse-order":len(r["indirect_reverse_order"])}
        elif name=="propagation":
            flags["cycle-or-downstream"]=len(r["cycle_or_downstream_nodes"])
        elif name=="correlation":
            flags=dict(Counter(f for x in r["claims"] for pair in x["pairs"] for f in pair["review_flags"]))
            flags["unknown-independence"]=sum(x["pair_states"].get("unknown",0) for x in r["claims"])
        elif name=="hypothesis_review":
            flags["untested-hypotheses"]=sum(not x["test_states"] for x in r["hypotheses"])
        queues[name]={k:v for k,v in sorted(flags.items()) if v}
    # Report summary only: no source excerpts, speaker names, laboratory
    # values, private identifiers, user-supplied limitations or full reports.
    # Case ID itself is supplied by the caller and must be public-safe.
    return dict(schema="lf.skywatch.synthesis-audit.v1",case_id=data["case_id"],input_sha256=digest(data),
                source_count=len(shared["sources"]),claim_count=len(shared["claims"]),
                coverage=coverage,review_queues=queues,limitations_count=len(data["limitations"]),
                review_status="human-review-required",
                scope="Offline structural orchestration only. Missing modules are not passed modules. Separate scientific domains are not automatically linked; declared evidence remains unverified. No truth score, automatic publication, operational sensor processing or private corpus export.")
def main():
    if len(sys.argv)!=2:raise SystemExit("Usage: python -m operations.synthesis INPUT.json")
    with Path(sys.argv[1]).open("rb") as f:raw=f.read(MAX_BYTES+1)
    print(json.dumps(audit(load(raw)),ensure_ascii=False,sort_keys=True,indent=2))
if __name__=="__main__":main()
