"""Audit declared documentary transmission; never infer provenance from similarity."""
from collections import Counter, defaultdict, deque
from operations.claim_audit import audit as claim_audit, identifier, require, nonempty
from operations.chronology import audit as chronology_audit, compare
from datetime import date

KINDS={"quotation","paraphrase","translation","summary","republication","commentary","correction"}
MODALITIES={"hypothetical","possible","probable","asserted","unknown"}
STANCE={"supports","contradicts","neutral","unclear"}
RANK={"hypothetical":0,"possible":1,"probable":2,"asserted":3}
MAX_NODES=1000
MAX_EDGES=10000

def audit(data):
    require(isinstance(data,dict) and set(data)=={"schema","chronology","mentions","transmissions"} and data["schema"]=="lf.skywatch.propagation.v1","Invalid envelope")
    ch=data["chronology"]
    require(isinstance(data["mentions"],list) and isinstance(data["transmissions"],list),"Invalid graph arrays")
    require(len(data["mentions"])<=MAX_NODES and len(data["transmissions"])<=MAX_EDGES,"Graph limit")
    time=chronology_audit(ch)
    sources={x["id"]:x for x in ch["sources"]}
    claims={x["id"] for x in ch["claims"]}
    events={x["id"]:x for x in time["events"]}
    raw_events={x["id"]:x for x in ch["events"]}
    nodes={};bounds={};seen_passages=set()
    for m in data["mentions"]:
        require(set(m)=={"id","source_id","claim_id","event_id","locator","modality","stance"},"Unexpected mention fields")
        key=identifier(m["id"])
        require(key not in nodes and m["source_id"] in sources and m["claim_id"] in claims and nonempty(m["locator"]),"Invalid mention")
        require(m["modality"] in MODALITIES and m["stance"] in STANCE,"Invalid attributed wording")
        signature=(m["source_id"],m["claim_id"],m["locator"])
        require(signature not in seen_passages,"Duplicate mention");seen_passages.add(signature)
        bound=None
        if m["event_id"] is not None:
            e=events.get(m["event_id"])
            require(e is not None and e["stage"] in {"public-release","media-report","correction"} and e["claim_id"] in {None,m["claim_id"]},"Unrelated chronology event")
            require(any(a["source_id"]==m["source_id"] for a in raw_events[m["event_id"]]["dates"]),"Event not attributed to mention source")
            # A conflicting date stays unknown; never substitute a file creation date.
            if e["asserted_range"]:bound=tuple(map(date.fromisoformat,e["asserted_range"]))
        else:
            pub=sources[m["source_id"]]["publication_date"]
            if pub:bound=(date.fromisoformat(pub),)*2
        nodes[key]=m;bounds[key]=bound
    adj=defaultdict(set);parents=defaultdict(set);seen=set();rows=[]
    for e in data["transmissions"]:
        require(set(e)=={"from","to","kind","citation_source_id","citation_locator"},"Unexpected transmission fields")
        a,b=e["from"],e["to"]
        require(a in nodes and b in nodes and a!=b and e["kind"] in KINDS,"Invalid transmission")
        require(e["citation_source_id"] in sources and nonempty(e["citation_locator"]),"Transmission needs evidence")
        sig=(a,b,e["kind"],e["citation_source_id"],e["citation_locator"])
        require(sig not in seen,"Duplicate transmission");seen.add(sig)
        adj[a].add(b);parents[b].add(a)
        u,v=nodes[a],nodes[b]
        same=u["claim_id"]==v["claim_id"]
        flags=[]
        if not same:flags.append("claim-change-review")
        if u["stance"]!=v["stance"]:flags.append("stance-change-review")
        if same and u["modality"] in RANK and v["modality"] in RANK and RANK[v["modality"]]>RANK[u["modality"]]:
            flags.append("certainty-increase-review")
        temporal=compare(bounds[a],bounds[b])
        if temporal=="after":flags.append("reverse-publication-order-review")
        rows.append(dict(e,temporal_order=temporal,review_flags=flags))
    indegree={k:len(parents[k]) for k in nodes}
    queue=deque(sorted(k for k in nodes if not indegree[k]));order=[];roots={}
    while queue:
        a=queue.popleft();order.append(a)
        roots[a]=set().union(*(roots[p] for p in parents[a])) if parents[a] else {a}
        for b in sorted(adj[a]):
            indegree[b]-=1
            if not indegree[b]:queue.append(b)
    unresolved=sorted(set(nodes)-set(order))
    # Root counts refer to the supplied graph only. A missing edge is not independence.
    output=[]
    for key in sorted(nodes):
        root_ids=roots.get(key)
        traced=set();unknown=0
        if root_ids is not None:
            for a in root_ids:
                s=sources[nodes[a]["source_id"]]
                if s["origin_status"]=="traced":traced.add(s["origin_group"])
                else:unknown+=1
        output.append(dict(id=key,source_id=nodes[key]["source_id"],claim_id=nodes[key]["claim_id"],
                           parents=sorted(parents[key]),graph_root_mentions=sorted(root_ids) if root_ids is not None else None,
                           declared_root_groups=sorted(traced) if root_ids is not None else None,
                           unknown_origin_roots=unknown if root_ids is not None else None))
    groups=[]
    for claim in sorted(claims):
        members=[x for x in output if x["claim_id"]==claim]
        src={x["source_id"] for x in members}
        unresolved_count=sum(x["graph_root_mentions"] is None for x in members)
        root_ids=set().union(*(set(x["graph_root_mentions"] or []) for x in members))
        traced=set().union(*(set(x["declared_root_groups"] or []) for x in members))
        groups.append(dict(claim_id=claim,mentions=len(members),distinct_sources=len(src),
                           graph_root_mentions=len(root_ids) if not unresolved_count else None,
                           declared_root_groups=len(traced) if not unresolved_count else None,
                           unresolved_lineages=unresolved_count))
    return dict(schema="lf.skywatch.propagation-audit.v1",mention_count=len(nodes),transmission_count=len(rows),
                mentions=output,transmissions=rows,claim_summaries=groups,
                transmission_kinds=dict(Counter(x["kind"] for x in rows)),
                review_flags=dict(Counter(f for x in rows for f in x["review_flags"])),
                cycle_detected=bool(unresolved),cycle_or_downstream_nodes=unresolved,
                scope="Declared transmission only. Flags require human review. No automatic semantic equivalence, verified independence, audience measurement, causal attribution or truth assessment.")
