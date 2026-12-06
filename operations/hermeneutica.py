"""Conservative bilingual discourse screening and explicit semantic-frame audit.

This module checks supplied text and annotations, not the truth or meaning of a
document by itself. It performs no network requests and emits no source text.
"""
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from operations.claim_audit import identifier, require, nonempty
from operations.propagation import audit as propagation_audit, MODALITIES, STANCE, RANK

SCHEMA="lf.skywatch.hermeneutica.v1"
MAX_INPUT=16*1024*1024
MAX_SNAPSHOT=2*1024*1024
VOICES={"author","reported","quotation","unknown"}
POLARITIES={"positive","negative","mixed","unknown"}
MODES={"quotation","paraphrase","summary","translation"}
CUES={
    "uncertainty":r"\b(?:peut-être|possiblement|probablement|possible|probable|incertain|incertaine|hypothèse|hypothétique|might|may|could|possibly|probably|possible|probable|uncertain|hypothesis|hypothetical)\b",
    "reported-speech":r"\b(?:selon|d'après|aurait déclaré|aurait affirmé|a déclaré|a affirmé|according to|reportedly|allegedly|said|claimed|reported)\b",
    "conditional":r"\b(?:si|pourrait|pourraient|serait|seraient|aurait|auraient|if|would|could|unless)\b",
    "negation":r"\b(?:pas|aucun|aucune|jamais|sans|not|never|no|neither|without)\b",
    "evidence-limitation":r"\b(?:non confirmé|non confirmée|non vérifié|non vérifiée|absence de preuve|pas de preuve|aucune preuve|non concluant|non concluante|unconfirmed|unverified|no evidence|insufficient evidence|inconclusive|not established)\b",
}
def digest(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()
def canonical(s):
    return " ".join(unicodedata.normalize("NFC",s).casefold().replace("’","'").split())
def cues(text):
    """Lexical indicators only: no automatic polarity, attribution or modality."""
    t=canonical(text)
    return sorted(k for k,p in CUES.items() if re.search(p,t))
def span(v,n):
    require(isinstance(v,list) and len(v)==2 and all(type(x) is int for x in v),"Invalid span")
    a,b=v
    require(0<=a<b<=n,"Span out of bounds")
    return a,b
def frame(f,claims):
    require(isinstance(f,dict) and set(f)=={"claim_id","speaker_chain","voice","modality","polarity","stance","qualifiers"},"Invalid frame fields")
    require(f["claim_id"] in claims and f["voice"] in VOICES and f["modality"] in MODALITIES and f["polarity"] in POLARITIES and f["stance"] in STANCE,"Invalid frame category")
    speakers=f["speaker_chain"]
    require(isinstance(speakers,list) and len(speakers)<=16 and all(nonempty(x) and len(x)<=200 for x in speakers),"Invalid speaker chain")
    if f["voice"]!="unknown":require(bool(speakers),"Explicit attribution required")
    if f["voice"] in {"reported","quotation"}:require(len(speakers)>=2,"Preserve reporting and reported voices")
    q=f["qualifiers"]
    require(isinstance(q,list) and len(q)<=64 and all(nonempty(x) and len(x)<=500 for x in q),"Invalid qualifiers")
    require(len({canonical(x) for x in q})==len(q),"Duplicate qualifiers")
    return f
def audit(data):
    require(isinstance(data,dict) and set(data)=={"schema","propagation","snapshots","annotations","proposals"} and data["schema"]==SCHEMA,"Invalid envelope")
    for k in ("snapshots","annotations","proposals"):
        require(isinstance(data[k],list) and len(data[k])<=10000,"Invalid array")
    prop=data["propagation"]
    propagation_audit(prop)
    sources={x["id"] for x in prop["chronology"]["sources"]}
    claims={x["id"] for x in prop["chronology"]["claims"]}
    mentions={x["id"]:x for x in prop["mentions"]}
    snapshots={};total=0
    for s in data["snapshots"]:
        require(isinstance(s,dict) and set(s)=={"source_id","text","sha256"},"Invalid snapshot fields")
        key=s["source_id"];t=s["text"]
        require(key in sources and key not in snapshots and nonempty(t),"Invalid snapshot")
        n=len(t.encode("utf-8"));total+=n
        require(n<=MAX_SNAPSHOT and total<=MAX_INPUT,"Snapshot size limit")
        require(s["sha256"]==digest(t),"Snapshot hash mismatch")
        snapshots[key]=s
    annotations={};ann_rows=[]
    for a in data["annotations"]:
        require(isinstance(a,dict) and set(a)=={"mention_id","span","context_span","frame"},"Invalid annotation fields")
        key=a["mention_id"]
        require(key in mentions and key not in annotations,"Invalid or duplicate annotation")
        m=mentions[key];s=snapshots.get(m["source_id"])
        require(s is not None,"Missing source snapshot")
        t=s["text"];lo,hi=span(a["span"],len(t));clo,chi=span(a["context_span"],len(t))
        require(clo<=lo<hi<=chi,"Context must enclose passage")
        require((clo<lo or hi<chi) or (lo==0 and hi==len(t)),"Context may not be cropped to passage alone")
        f=frame(a["frame"],claims)
        require(f["claim_id"]==m["claim_id"] and f["modality"]==m["modality"] and f["stance"]==m["stance"],"Frame contradicts supplied mention")
        passage=t[lo:hi];ctx=t[clo:chi]
        outside=t[clo:lo]+" "+t[hi:chi]
        row=dict(mention_id=key,source_id=m["source_id"],snapshot_sha256=s["sha256"],span=[lo,hi],context_span=[clo,chi],
                 passage_sha256=digest(passage),context_sha256=digest(ctx),passage_cues=cues(passage),outside_passage_cues=cues(outside),
                 context_is_full_snapshot=(clo==0 and chi==len(t)))
        annotations[key]=(f,passage,row)
        ann_rows.append(row)
    require(set(annotations)==set(mentions),"Annotation coverage must match mentions")
    require(set(snapshots)=={m["source_id"] for m in mentions.values()},"Snapshot coverage must match mention sources")
    ids=set();rows=[]
    for p in data["proposals"]:
        require(isinstance(p,dict) and set(p)=={"id","mention_id","mode","text","frame"},"Invalid proposal fields")
        key=identifier(p["id"]);mid=p["mention_id"]
        require(key not in ids and mid in annotations and p["mode"] in MODES and nonempty(p["text"]) and len(p["text"])<=100000,"Invalid proposal")
        ids.add(key);original,passage,ann=annotations[mid];new=frame(p["frame"],claims)
        flags=[]
        if p["mode"]=="quotation" and p["text"]!=passage:flags.append("quotation-mismatch")
        if original["claim_id"]!=new["claim_id"]:flags.append("claim-change-review")
        if original["speaker_chain"]!=new["speaker_chain"]:flags.append("attribution-change-review")
        if original["voice"]!=new["voice"]:flags.append("voice-change-review")
        if original["polarity"]!=new["polarity"]:flags.append("polarity-change-review")
        if original["stance"]!=new["stance"]:flags.append("stance-change-review")
        om,nm=original["modality"],new["modality"]
        if om!=nm:
            if om in RANK and nm in RANK and RANK[nm]>RANK[om]:flags.append("certainty-increase-review")
            else:flags.append("modality-change-review")
        if not {canonical(x) for x in original["qualifiers"]}<={canonical(x) for x in new["qualifiers"]}:flags.append("qualifier-loss-review")
        if {canonical(x) for x in new["qualifiers"]}-{canonical(x) for x in original["qualifiers"]}:flags.append("qualifier-addition-review")
        proposal_cues=cues(p["text"])
        missing=sorted(set(ann["passage_cues"])-set(proposal_cues))
        if missing:flags.append("lexical-cue-loss-review")
        outside_missing=sorted(set(ann["outside_passage_cues"])-set(proposal_cues))
        if outside_missing:flags.append("context-cue-omission-review")
        rows.append(dict(id=key,mention_id=mid,mode=p["mode"],proposal_sha256=digest(p["text"]),
                         review_flags=flags,missing_passage_cues=missing,missing_context_cues=outside_missing,
                         status="review-required" if flags else "no-structural-discrepancy-detected"))
    return dict(schema="lf.skywatch.hermeneutica-audit.v1",snapshot_count=len(snapshots),annotation_count=len(annotations),proposal_count=len(rows),
                annotations=ann_rows,proposals=rows,review_flags=dict(Counter(f for x in rows for f in x["review_flags"])),
                scope="Checks supplied snapshot integrity, spans, human-supplied annotations and lexical indicators only. No semantic equivalence, authorship, source authenticity, verified public permissions, or truth assessment. No automatic publication.")
def main():
    if len(sys.argv)!=2:raise SystemExit("Usage: python -m operations.hermeneutica INPUT.json")
    with Path(sys.argv[1]).open("rb") as f:raw=f.read(MAX_INPUT+1)
    require(len(raw)<=MAX_INPUT,"Input size limit")
    print(json.dumps(audit(json.loads(raw)),ensure_ascii=False,indent=2))
if __name__=="__main__":main()
