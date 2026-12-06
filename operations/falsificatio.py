"""Offline audit of declared hypothesis tests for documentary and laboratory research.

No experiment design, operational sensor processing, automatic truth inference,
or claims of authenticated preregistration. The result is a consistency review.
"""
from collections import Counter
from datetime import date
from operations.claim_audit import audit as claim_audit, identifier, require, nonempty, day

OUTCOMES={"present","absent","inconclusive"}
TEST_KINDS={"documentary-review","laboratory-benchmark"}
MAX_RECORDS=2000

def citation(c,sources):
    require(isinstance(c,dict) and set(c)=={"source_id","locator"} and c["source_id"] in sources and nonempty(c["locator"]),"Traceable citation required")
def notes(x):
    require(isinstance(x,list) and x and all(nonempty(v) for v in x),"Explicit limitations required")
def audit(data):
    require(isinstance(data,dict) and set(data)=={"schema","sources","hypotheses","tests","results"} and data["schema"]=="lf.skywatch.falsificatio.v1","Invalid envelope")
    for k in ("hypotheses","tests","results"):
        require(isinstance(data[k],list) and len(data[k])<=MAX_RECORDS,"Record limit")
    claim_audit({"schema":"lf.skywatch.claims.v1","sources":data["sources"],"claims":[]})
    sources={x["id"]:x for x in data["sources"]}
    hypotheses={};tests={};results={}
    for h in data["hypotheses"]:
        require(isinstance(h,dict) and set(h)=={"id","statement","scope","assumptions","limitations","citation"},"Invalid hypothesis fields")
        key=identifier(h["id"])
        require(key not in hypotheses and nonempty(h["statement"]) and nonempty(h["scope"]),"Invalid hypothesis")
        notes(h["assumptions"]);notes(h["limitations"]);citation(h["citation"],sources)
        hypotheses[key]=h
    for t in data["tests"]:
        require(isinstance(t,dict) and set(t)=={"id","kind","question","criteria_date","citation","predictions","limitations"},"Invalid test fields")
        key=identifier(t["id"])
        require(key not in tests and t["kind"] in TEST_KINDS and nonempty(t["question"]),"Invalid test")
        day(t["criteria_date"]);citation(t["citation"],sources);notes(t["limitations"])
        require(isinstance(t["predictions"],list) and 2<=len(t["predictions"])<=100,"Competing hypotheses required")
        p={}
        for x in t["predictions"]:
            require(isinstance(x,dict) and set(x)=={"hypothesis_id","expected","refuting"},"Invalid prediction fields")
            h=x["hypothesis_id"]
            require(h in hypotheses and h not in p,"Invalid hypothesis reference")
            for k in ("expected","refuting"):
                require(isinstance(x[k],list) and x[k] and len(set(x[k]))==len(x[k]) and set(x[k])<={"present","absent"},"Invalid decisive outcome")
            require(not set(x["expected"])&set(x["refuting"]),"Overlapping prediction criteria")
            p[h]=x
        tests[key]=(t,p)
    for r in data["results"]:
        require(isinstance(r,dict) and set(r)=={"test_id","outcome","observation_date","criteria_followed","assumptions_status","quality_status","citation","limitations"},"Invalid result fields")
        key=r["test_id"]
        require(key in tests and key not in results and r["outcome"] in OUTCOMES,"Invalid or duplicate result")
        day(r["observation_date"]);citation(r["citation"],sources);notes(r["limitations"])
        require(r["criteria_followed"] in {"yes","no","unknown"} and r["assumptions_status"] in {"met-as-reported","not-met","unknown"} and r["quality_status"] in {"adequate-as-reported","inadequate","unknown"},"Invalid assessment state")
        results[key]=r
    rows=[];by_h={k:Counter() for k in hypotheses}
    for key,(t,p) in sorted(tests.items()):
        r=results.get(key)
        signatures={(tuple(sorted(x["expected"])),tuple(sorted(x["refuting"]))) for x in p.values()}
        discriminating=len(signatures)>1
        flags=[]
        if not discriminating:flags.append("identical-predictions")
        if r is None:flags.append("result-missing")
        else:
            if not t["criteria_date"] or not r["observation_date"]:flags.append("temporal-order-unknown")
            elif t["criteria_date"]>=r["observation_date"]:flags.append("criteria-not-established-before-observation")
            if r["criteria_followed"]!="yes":flags.append("criteria-adherence-unresolved")
            if r["assumptions_status"]!="met-as-reported":flags.append("assumptions-unresolved")
            if r["quality_status"]!="adequate-as-reported":flags.append("quality-unresolved")
            if r["outcome"]=="inconclusive":flags.append("inconclusive-result")
        assessments=[]
        for h,x in sorted(p.items()):
            if flags:state="not-evaluable"
            elif r["outcome"] in x["refuting"]:state="inconsistent-with-declared-prediction"
            elif r["outcome"] in x["expected"]:state="consistent-with-declared-prediction"
            else:state="undetermined"
            by_h[h][state]+=1
            assessments.append(dict(hypothesis_id=h,state=state))
        rows.append(dict(test_id=key,discriminating_as_declared=discriminating,review_flags=flags,assessments=assessments))
    return dict(schema="lf.skywatch.falsificatio-audit.v1",hypothesis_count=len(hypotheses),test_count=len(tests),result_count=len(results),
                tests=rows,hypotheses=[dict(id=k,test_states=dict(v)) for k,v in sorted(by_h.items())],
                review_flags=dict(Counter(f for x in rows for f in x["review_flags"])),
                scope="Consistency with declared criteria only; no authenticated preregistration, causal inference, probability ranking, automatic acceptance or definitive falsification. Assumptions and quality are attributed assessments.")
