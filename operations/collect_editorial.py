"""Import verified editorial metadata from Lux Ferox, never scientific evidence."""
import hashlib
import json
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

BASE="https://crowleycoofficial-ops.github.io/"
SOURCE="https://francoismathieu.substack.com"
MAX=8*1024*1024
TOPICS={"ai","uap","history","craft","science","society","publishing","other"}
ROOT=Path(__file__).resolve().parents[1]/"observatory"/"editorial"
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kw): return None
def fetch(path):
    if path not in {"data-manifest.json","substack-miners.json"}:raise ValueError("Unexpected path")
    req=urllib.request.Request(BASE+path,headers={"User-Agent":"LuxFerox-MINERS/Editorial","Accept":"application/json"})
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=30) as r:
        raw=r.read(MAX+1)
    if len(raw)>MAX:raise ValueError("Document too large")
    return raw
def validate(raw,manifest):
    checks=json.loads(manifest)
    if checks.get("algorithm")!="SHA-256":raise ValueError("Invalid manifest algorithm")
    matches=[x for x in checks["files"] if x.get("path")=="substack-miners.json"]
    digest=hashlib.sha256(raw).hexdigest()
    if len(matches)!=1 or matches[0].get("sha256")!=digest or matches[0].get("bytes")!=len(raw):raise ValueError("Manifest mismatch")
    p=json.loads(raw)
    if p.get("schema")!="lf.miners.editorial.v1" or p.get("source")!=SOURCE:raise ValueError("Unexpected corpus")
    records=p["records"]
    if not isinstance(records,list) or len(records)>10000:raise ValueError("Invalid records")
    result={}
    for x in records:
        if set(x)!={"id","source","title","date","topics","coverage","text_sha256","reference_count","status","evidence_scope"}:raise ValueError("Unexpected record fields")
        u=urlsplit(x["source"])
        if u.scheme!="https" or u.netloc!="francoismathieu.substack.com" or not re.fullmatch(r"/p/[a-zA-Z0-9_-]+",u.path) or u.query or u.fragment:raise ValueError("Invalid source URL")
        ident="substack-"+hashlib.sha256(x["source"].encode()).hexdigest()[:20]
        if x["id"]!=ident or ident in result:raise ValueError("Invalid or duplicate ID")
        if x["status"]!="author-editorial-unreviewed" or x["evidence_scope"]!="editorial-only":raise ValueError("Evidence promotion forbidden")
        if not isinstance(x["title"],str) or not x["title"].strip() or len(x["title"])>600:raise ValueError("Invalid title")
        if x["date"]:date.fromisoformat(x["date"])
        if not isinstance(x["topics"],list) or not x["topics"] or not set(x["topics"])<=TOPICS:raise ValueError("Invalid topics")
        if type(x["reference_count"]) is not int or x["reference_count"]<0:raise ValueError("Invalid count")
        if x["coverage"]=="full-text":
            if not isinstance(x["text_sha256"],str) or not re.fullmatch(r"[a-f0-9]{64}",x["text_sha256"]):raise ValueError("Invalid content hash")
        elif x["coverage"]!="metadata" or x["text_sha256"] is not None:raise ValueError("Invalid coverage")
        result[ident]=x
    return {"schema":"lf.miners.editorial.registry.v1","source":BASE+"substack-miners.json","manifest":BASE+"data-manifest.json","source_sha256":digest,"promotion":"none","total":len(result),"records":result}
def collect():
    # A missing deployment or mismatching version must never replace a good snapshot.
    raw=fetch("substack-miners.json")
    registry=validate(raw,fetch("data-manifest.json"))
    ROOT.mkdir(parents=True,exist_ok=True)
    path=ROOT/"registry.json";tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(registry,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    tmp.replace(path)
    print("Verified editorial records:",registry["total"])
if __name__=="__main__":collect()
