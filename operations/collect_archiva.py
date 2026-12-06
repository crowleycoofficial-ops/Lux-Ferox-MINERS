"""Import public administrative bibliography only; never observation data."""
import hashlib,json,re,urllib.request
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
from operations.collect_editorial import BASE,NoRedirect

MAX=2*1024*1024
EXCHANGE="archiva-publica-exchange.json"
MANIFEST="data-manifest.json"
HOSTS={"FR":{"www.archives-nationales.culture.gouv.fr"},"US":{"www.archives.gov","www.foia.gov"},"GB":{"discovery.nationalarchives.gov.uk"}}
FIELDS={"id","title","institution","country","accession","edition","release","release_date","source_url","status","coverage","evidence_scope"}
ROOT=Path(__file__).resolve().parents[1]/"observatory"/"public-archives"
def require(ok,msg):
    if not ok:raise ValueError(msg)
def unique(pairs):
    out={}
    for k,v in pairs:
        require(k not in out,"Duplicate JSON field");out[k]=v
    return out
def decode(raw):
    require(len(raw)<=MAX,"Size limit")
    return json.loads(raw,object_pairs_hook=unique)
def fetch(path):
    require(path in {EXCHANGE,MANIFEST},"Unexpected path")
    req=urllib.request.Request(BASE+path,headers={"User-Agent":"LuxFerox-MINERS/PublicArchives","Accept":"application/json"})
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=20) as r:raw=r.read(MAX+1)
    require(len(raw)<=MAX,"Size limit")
    return raw
def validate(raw,manifest):
    m=decode(manifest);digest=hashlib.sha256(raw).hexdigest()
    require(m.get("algorithm")=="SHA-256","Invalid algorithm")
    checks=[x for x in m["files"] if x.get("path")==EXCHANGE]
    require(len(checks)==1 and checks[0].get("sha256")==digest and checks[0].get("bytes")==len(raw),"Manifest mismatch")
    p=decode(raw)
    require(set(p)=={"schema","scope","records"} and p["schema"]=="lf.archiva-publica.exchange.v1","Invalid envelope")
    require(isinstance(p["records"],list) and len(p["records"])<=500,"Invalid record count")
    rows={}
    for x in p["records"]:
        require(isinstance(x,dict) and set(x)==FIELDS,"Unexpected record fields")
        for k in ("id","title","institution","accession","edition","source_url"):
            require(isinstance(x[k],str) and 0<len(x[k].strip())<=2000 and not any(ord(c)<32 for c in x[k]),"Invalid field")
        require(re.fullmatch(r"[a-z0-9-]{1,60}",x["id"]) and x["id"] not in rows,"Invalid or duplicate ID")
        u=urlsplit(x["source_url"])
        require(u.scheme=="https" and u.netloc in HOSTS.get(x["country"],set()) and u.path.strip("/") and not u.query and not u.fragment and not "\\" in x["source_url"] and not any(c.isspace() for c in x["source_url"]),"Invalid public source")
        require(x["release"] in {"official-publication","public-foia-release","public-declassified-release"} and x["status"] in {"reference-only","approved-missing","preserved-exact"},"Invalid release or preservation")
        require(x["coverage"]=="metadata-only" and x["evidence_scope"]=="bibliographic-only","Evidence promotion forbidden")
        if x["release_date"] is not None:
            require(isinstance(x["release_date"],str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}",x["release_date"]),"Invalid release date")
            date.fromisoformat(x["release_date"])
        rows[x["id"]]=x
    return dict(schema="lf.miners.public-archives.registry.v1",source=BASE+EXCHANGE,source_sha256=digest,promotion="none",total=len(rows),records=rows)
def collect():
    registry=validate(fetch(EXCHANGE),fetch(MANIFEST))
    ROOT.mkdir(parents=True,exist_ok=True)
    path=ROOT/"registry.json";tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(registry,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    tmp.replace(path)
    print("Public administrative references:",registry["total"])
if __name__=="__main__":collect()
