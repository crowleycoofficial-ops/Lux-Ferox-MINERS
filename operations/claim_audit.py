"""Offline documentary claim audit. Never infer physical truth from circulation."""
import re
import ipaddress
from collections import Counter
from datetime import date
from urllib.parse import urlsplit

KINDS={"primary-document","secondary-report","reported-observation","instrumental-study","hypothesis","commentary"}
RELATIONS={"supports","contradicts","context"}
LAYERS={"physical","technology","institutional","information","methodology"}
STATES={"unassessed","insufficient","contested","documented-statement"}
ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$")
def require(value,message):
    if not value: raise ValueError(message)
def identifier(x):
    require(isinstance(x,str) and ID.fullmatch(x),"Invalid identifier")
    return x
def day(x):
    if x is None:return
    require(isinstance(x,str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}",x),"Invalid date precision")
    date.fromisoformat(x)
def nonempty(x):
    return isinstance(x,str) and bool(x.strip())
def check_public_url(url):
    require(nonempty(url),"Missing source URL")
    require(not any(c.isspace() or ord(c)<32 or ord(c)==127 for c in url) and "\\" not in url,"Invalid URL characters")
    u=urlsplit(url)
    require(u.scheme=="https" and u.hostname and u.username is None and u.password is None and not u.query and not u.fragment and u.port in (None,443),"Use clean HTTPS source link")
    host=u.hostname.rstrip(".").lower()
    require(re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+",host) is not None,"Use a DNS hostname")
    try:
        ipaddress.ip_address(host)
    except ValueError:pass
    else:raise ValueError("IP address locators not supported")
    blocked={"drive.google.com","docs.google.com","mail.google.com","googleusercontent.com","signal.org","signal.me","sharepoint.com","onedrive.live.com","dropbox.com","dropboxusercontent.com","localhost","local","internal","onion"}
    require(not any(host==x or host.endswith("."+x) for x in blocked),"Restricted communication or shared storage locator")
def audit(data):
    require(set(data)=={"schema","sources","claims"} and data["schema"]=="lf.skywatch.claims.v1","Invalid envelope")
    require(isinstance(data["sources"],list) and isinstance(data["claims"],list),"Invalid lists")
    sources={}
    for s in data["sources"]:
        require(set(s)=={"id","url","title","publication_date","kind","visibility","origin_group","origin_status"},"Unexpected source fields")
        key=identifier(s["id"])
        require(key not in sources,"Duplicate source")
        require(s["visibility"]=="public" and s["kind"] in KINDS and nonempty(s["title"]),"Invalid public source")
        day(s["publication_date"]);check_public_url(s["url"])
        if s["origin_status"]=="traced":
            identifier(s["origin_group"])
        else:
            require(s["origin_status"]=="unknown" and s["origin_group"] is None,"Unknown origin cannot imply independence")
        sources[key]=s
    seen=set();rows=[]
    for c in data["claims"]:
        require(set(c)=={"id","statement","layer","event_date","status","evidence","limitations","alternatives"},"Unexpected claim fields")
        key=identifier(c["id"])
        require(key not in seen and c["layer"] in LAYERS and c["status"] in STATES and nonempty(c["statement"]),"Invalid claim")
        seen.add(key);day(c["event_date"])
        require(isinstance(c["limitations"],list) and c["limitations"] and all(map(nonempty,c["limitations"])),"Explicit limitations required")
        require(isinstance(c["alternatives"],list) and all(map(nonempty,c["alternatives"])),"Invalid alternatives")
        require(isinstance(c["evidence"],list),"Invalid evidence list")
        links=set();groups={"supports":set(),"contradicts":set(),"context":set()};unknown=0;direct=False
        for e in c["evidence"]:
            require(set(e)=={"source_id","relation","locator"},"Invalid evidence fields")
            sid=e["source_id"];rel=e["relation"]
            require(sid in sources and rel in RELATIONS and nonempty(e["locator"]),"Untraceable evidence")
            pair=(sid,rel,e["locator"]);require(pair not in links,"Duplicate citation");links.add(pair)
            s=sources[sid]
            if s["origin_status"]=="traced":groups[rel].add(s["origin_group"])
            else:unknown+=1
            if rel=="supports" and s["kind"]=="primary-document":direct=True
        if c["status"]=="documented-statement":
            require(c["layer"] in {"institutional","information"} and direct,"Only a directly sourced documentary statement may use this state")
        rows.append({"id":key,"status":c["status"],"citations":len(links),
                     "traced_support_origins":len(groups["supports"]),
                     "traced_contradiction_origins":len(groups["contradicts"]),
                     "unknown_origin_citations":unknown,
                     "opposing_origin_overlap":len(groups["supports"] & groups["contradicts"])})
    return {"schema":"lf.skywatch.claim-audit.v1","source_count":len(sources),"claim_count":len(rows),
            "states":dict(Counter(x["status"] for x in rows)),"records":rows,
            "scope":"Structural audit only; no independent corroboration, truth finding or automatic promotion."}
