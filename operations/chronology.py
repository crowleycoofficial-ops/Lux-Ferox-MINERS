"""Chronological audit of attributed documentary dates, not causal inference."""
import calendar
import re
from collections import Counter, defaultdict, deque
from datetime import date
from operations.claim_audit import audit as claim_audit, identifier, require, nonempty

STAGES={"event","observation","recording","drafting","submission","classification","declassification","public-release","media-report","correction","access"}
PRECISIONS={"day","month","year","range","unknown"}
MAX_EVENTS=1000
MAX_ASSERTIONS=10000

def interval(obj):
    require(isinstance(obj,dict) and set(obj)=={"precision","value"},"Invalid date object")
    p,v=obj["precision"],obj["value"]
    require(p in PRECISIONS,"Invalid precision")
    if p=="unknown":
        require(v is None,"Unknown date must be null")
        return None
    def exact(x):
        require(isinstance(x,str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}",x),"Invalid day")
        return date.fromisoformat(x)
    if p=="day":
        d=exact(v);return d,d
    if p=="month":
        require(isinstance(v,str) and re.fullmatch(r"\d{4}-\d{2}",v),"Invalid month")
        y,m=map(int,v.split("-"))
        return date(y,m,1),date(y,m,calendar.monthrange(y,m)[1])
    if p=="year":
        require(isinstance(v,str) and re.fullmatch(r"\d{4}",v),"Invalid year")
        y=int(v);return date(y,1,1),date(y,12,31)
    require(isinstance(v,list) and len(v)==2,"Range requires two day boundaries")
    lo,hi=map(exact,v);require(lo<=hi,"Reversed interval")
    return lo,hi

def compare(a,b):
    if a is None or b is None:return "unknown"
    if a[1]<b[0]:return "before"
    if b[1]<a[0]:return "after"
    if a[0]==a[1]==b[0]==b[1]:return "same-day"
    return "overlap-or-undetermined"

def audit(data):
    require(isinstance(data,dict) and set(data)=={"schema","sources","claims","events","relations"} and data["schema"]=="lf.skywatch.chronology.v1","Invalid envelope")
    for k in ("sources","claims","events","relations"):
        require(isinstance(data[k],list),"Expected list")
    require(len(data["events"])<=MAX_EVENTS and len(data["relations"])<=MAX_ASSERTIONS and len(data["sources"])<=MAX_ASSERTIONS and len(data["claims"])<=MAX_ASSERTIONS,"Input limit")
    claim_audit({"schema":"lf.skywatch.claims.v1","sources":data["sources"],"claims":data["claims"]})
    sources={x["id"]:x for x in data["sources"]}
    claims={x["id"] for x in data["claims"]}
    events={};bounds={};rows=[];assertions=0
    for e in data["events"]:
        require(set(e)=={"id","claim_id","stage","label","dates"},"Invalid event fields")
        key=identifier(e["id"])
        require(key not in events and e["stage"] in STAGES and nonempty(e["label"]),"Invalid event")
        require(e["claim_id"] is None or e["claim_id"] in claims,"Unknown claim")
        require(isinstance(e["dates"],list) and e["dates"],"Dates must be explicit, including unknown")
        assertions+=len(e["dates"]);require(assertions<=MAX_ASSERTIONS,"Too many date assertions")
        seen=set();known=[];unknown=0;precision=Counter()
        for d in e["dates"]:
            require(set(d)=={"date","source_id","locator"},"Invalid date assertion")
            require(d["source_id"] in sources and nonempty(d["locator"]),"Date requires traceable citation")
            b=interval(d["date"]);p=d["date"]["precision"]
            signature=(d["source_id"],d["locator"],p,b)
            require(signature not in seen,"Duplicate date assertion");seen.add(signature)
            precision[p]+=1
            if b is None:unknown+=1
            else:known.append(b)
        state="unknown";bound=None
        if known:
            lo=max(x[0] for x in known);hi=min(x[1] for x in known)
            if lo>hi:state="conflicting-dates"
            else:
                state="compatible-as-reported"
                # Use the outer envelope, not a falsely precise intersection.
                bound=(min(x[0] for x in known),max(x[1] for x in known))
        events[key]=e;bounds[key]=bound
        rows.append(dict(id=key,claim_id=e["claim_id"],stage=e["stage"],date_state=state,
                         asserted_range=[x.isoformat() for x in bound] if bound else None,
                         date_assertions=len(e["dates"]),unknown_assertions=unknown,precisions=dict(precision)))
    relations=[];seen=set();adj=defaultdict(set);indegree={k:0 for k in events}
    for r in data["relations"]:
        require(set(r)=={"earlier","later","source_id","locator"},"Invalid relation fields")
        a,b=r["earlier"],r["later"]
        require(a in events and b in events and a!=b and r["source_id"] in sources and nonempty(r["locator"]),"Invalid order citation")
        sig=(a,b,r["source_id"],r["locator"]);require(sig not in seen,"Duplicate order citation");seen.add(sig)
        if b not in adj[a]:adj[a].add(b);indegree[b]+=1
        comparison=compare(bounds[a],bounds[b])
        state={"before":"compatible","after":"contradicted","same-day":"same-day-order-unknown","unknown":"unknown","overlap-or-undetermined":"undetermined"}[comparison]
        relations.append(dict(earlier=a,later=b,source_id=r["source_id"],locator=r["locator"],state=state))
    # Edges are asserted strict chronological orders, not causal links.
    queue=deque(sorted(k for k,v in indegree.items() if not v));order=[]
    while queue:
        a=queue.popleft();order.append(a)
        for b in sorted(adj[a]):
            indegree[b]-=1
            if not indegree[b]:queue.append(b)
    cyclic_or_downstream=sorted(set(events)-set(order))
    # Detect definite reverse ordering of endpoints of any asserted path.
    indirect=[]
    for a in sorted(events):
        visited=set();stack=list(adj[a])
        while stack:
            b=stack.pop()
            if b in visited:continue
            visited.add(b);stack.extend(adj[b]-visited)
        for b in sorted(visited-adj[a]-{a}):
            if compare(bounds[a],bounds[b])=="after":
                indirect.append({"earlier":a,"later":b})
    return {"schema":"lf.skywatch.chronology-audit.v1","events":rows,"relations":relations,
            "event_count":len(rows),"date_assertions":assertions,
            "date_states":dict(Counter(x["date_state"] for x in rows)),
            "relation_states":dict(Counter(x["state"] for x in relations)),
            "order_cycle_detected":bool(cyclic_or_downstream),
            "cycle_or_downstream_nodes":cyclic_or_downstream,"indirect_reverse_order":indirect,
            "scope":"Reported-date consistency only; no authenticity, causality or truth assessment. Day precision cannot order same-day events."}
