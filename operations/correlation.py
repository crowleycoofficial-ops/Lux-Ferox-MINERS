"""Conservative documentary correlation; no inferred independence or truth scores."""
from collections import defaultdict, Counter
from itertools import combinations
from operations.claim_audit import require, nonempty
from operations.propagation import audit as propagation_audit

KINDS={"shared-document","shared-witness","shared-dataset","shared-method","republication","other-dependency"}
MAX_CITATIONS=200
MAX_PAIRS=10000

def audit(data):
    require(isinstance(data,dict) and set(data)=={"schema","propagation","dependencies","comparisons"} and data["schema"]=="lf.skywatch.correlation.v1","Invalid envelope")
    for k in ("dependencies","comparisons"):
        require(isinstance(data[k],list) and len(data[k])<=MAX_PAIRS,"Invalid assessment list")
    p=data["propagation"];report=propagation_audit(p)
    sources={x["id"]:x for x in p["chronology"]["sources"]}
    claims={x["id"]:x for x in p["chronology"]["claims"]}
    mentions={x["id"]:x for x in p["mentions"]}
    cited={cid:{e["source_id"] for e in c["evidence"] if e["relation"]!="context"} for cid,c in claims.items()}
    for ids in cited.values():require(len(ids)<=MAX_CITATIONS,"Too many sources for pair audit")
    dependencies=defaultdict(list);comparisons={}
    def pair(row):
        cid=row["claim_id"];a,b=row["a"],row["b"]
        require(cid in claims and a!=b and a in cited[cid] and b in cited[cid],"Pair must cite same claim")
        require(row["basis_source_id"] in sources and nonempty(row["locator"]),"Assessment requires citation")
        return cid,*sorted((a,b))
    seen=set()
    for x in data["dependencies"]:
        require(set(x)=={"claim_id","a","b","kind","basis_source_id","locator"} and x["kind"] in KINDS,"Invalid dependency")
        key=pair(x);sig=(*key,x["kind"],x["basis_source_id"],x["locator"])
        require(sig not in seen,"Duplicate dependency");seen.add(sig)
        dependencies[key].append(x["kind"])
    for x in data["comparisons"]:
        require(set(x)=={"claim_id","a","b","comparability","independence","basis_source_id","locator","limitations"},"Invalid comparison")
        key=pair(x)
        require(key not in comparisons and x["comparability"] in {"comparable","not-comparable","unknown"} and x["independence"] in {"independent-as-assessed","dependent-as-assessed","unknown"},"Invalid pair assessment")
        require(isinstance(x["limitations"],list) and x["limitations"] and all(map(nonempty,x["limitations"])),"Explicit limitations required")
        comparisons[key]=x
    rows=[];total_pairs=0
    for cid,c in sorted(claims.items()):
        ids=sorted(cited[cid]);total_pairs+=len(ids)*(len(ids)-1)//2
        require(total_pairs<=MAX_PAIRS,"Pair budget exceeded")
        stances=defaultdict(set)
        for e in c["evidence"]:
            if e["relation"]!="context":stances[e["source_id"]].add(e["relation"])
        # Conservative claim-specific clusters: a shared ancestor or declared
        # dependence joins clusters, but absence of a connection proves nothing.
        relevant={mid for mid,m in mentions.items() if m["claim_id"]==cid}
        lineage={x["id"]:x for x in report["mentions"] if x["id"] in relevant}
        roots=defaultdict(set);root_groups=defaultdict(set);unresolved=set()
        for mid,m in lineage.items():
            sid=m["source_id"]
            if m["graph_root_mentions"] is None:unresolved.add(sid)
            else:
                roots[sid].update(m["graph_root_mentions"])
                root_groups[sid].update(m["declared_root_groups"])
                if m["unknown_origin_roots"]:unresolved.add(sid)
        parent={s:s for s in ids}
        def find(a):
            while parent[a]!=a:
                parent[a]=parent[parent[a]];a=parent[a]
            return a
        def union(a,b):
            a,b=find(a),find(b)
            if a!=b:parent[max(a,b)]=min(a,b)
        direct={}
        for a,b in combinations(ids,2):
            key=(cid,a,b);x=comparisons.get(key);sa,sb=sources[a],sources[b];why=[]
            if sa["url"]==sb["url"]:why.append("same-source-url")
            if sa["origin_group"] is not None and sa["origin_group"]==sb["origin_group"]:why.append("same-declared-origin")
            if roots[a]&roots[b]:why.append("shared-graph-root")
            if root_groups[a]&root_groups[b]:why.append("shared-declared-root-group")
            why.extend(sorted(set(dependencies.get(key,[]))))
            if x and x["independence"]=="dependent-as-assessed":why.append("declared-dependent")
            if why:union(a,b)
            direct[(a,b)]=why
        clusters=defaultdict(list)
        for sid in ids:clusters[find(sid)].append(sid)
        pairs=[]
        for a,b in combinations(ids,2):
            key=(cid,a,b);x=comparisons.get(key);why=direct[(a,b)]
            linked=find(a)==find(b)
            assessed=x["independence"] if x else "unknown"
            comparable=x["comparability"] if x else "unknown"
            if linked:
                state="dependency-linked"
                if not why:why=["indirect-dependency-path"]
            elif assessed=="independent-as-assessed" and not ({a,b}&unresolved) and all(sources[s]["origin_status"]=="traced" for s in (a,b)):
                state="independence-declared"
            else:state="unknown"
            flags=[]
            if linked and assessed=="independent-as-assessed":flags.append("independence-conflict-review")
            if {a,b}&unresolved:flags.append("lineage-incomplete-review")
            if comparable=="comparable" and any(v!=w for v in stances[a] for w in stances[b]):flags.append("opposing-evidence-review")
            pairs.append(dict(a=a,b=b,dependency_state=state,comparability=comparable,dependency_reasons=why,
                              stance_a=sorted(stances[a]),stance_b=sorted(stances[b]),review_flags=flags))
        rows.append(dict(claim_id=cid,citation_sources=len(ids),context_sources=len({e["source_id"] for e in c["evidence"] if e["relation"]=="context"}),
                         dependency_clusters=sorted(clusters.values()),pairs=pairs,pair_states=dict(Counter(x["dependency_state"] for x in pairs)),
                         mixed_stance_sources=sorted(s for s in ids if len(stances[s])>1),
                         review_flags=dict(Counter(f for x in pairs for f in x["review_flags"]))))
    return dict(schema="lf.skywatch.correlation-audit.v1",claim_count=len(rows),pair_count=total_pairs,claims=rows,
                scope="Claim-specific documentary dependency screening. Clusters are conservative connected groups, not equivalence classes of evidence or independent confirmations. Comparability and independence are attributed assessments, not verified facts. No truth score or automatic promotion.")
