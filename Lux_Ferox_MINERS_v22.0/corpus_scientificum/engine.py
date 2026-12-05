"""Frozen metadata inventory of the v10.9 benchmark corpus; no execution of inputs."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
# Freeze the inherited inventory; new campaigns must not silently change this scope.
CATALOG=Path(__file__).with_name('SOURCES.json')
def run():
    sources=json.loads(CATALOG.read_text()); rows=[]
    for item in sources:
        p=ROOT/item['path']; raw=p.read_bytes(); digest=hashlib.sha256(raw).hexdigest()
        if digest!=item['sha256']:raise ValueError('source changed: '+item['path'])
        data=json.loads(raw); payload=data.get('report',data)
        rows.append({**item,'bytes':len(raw),'schema':payload.get('schema'), 'kind':'benchmark' if p.name=='BENCHMARK_OFFLINE.json' else 'campaign_report'})
    return {'schema':'corpus.fixed.v1','scope':'frozen v10.9 benchmarks and example REPORT.json files; metadata only','entries':rows,'benchmark_count':sum(x['kind']=='benchmark' for x in rows),'campaign_count':sum(x['kind']=='campaign_report' for x in rows),'distinct_contents':len({x['sha256'] for x in rows}),'semantic_index':False,'physical_validation':False}
def query(report,term):
    if not isinstance(term,str) or not term.strip():raise ValueError('nonempty term required')
    t=term.casefold();return [x for x in report['entries'] if t in x['path'].casefold() or t in (x['schema'] or '').casefold()]
