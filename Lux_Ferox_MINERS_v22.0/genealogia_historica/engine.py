"""Synthetic textual/ oral/ material attestation, not origin attribution."""
import json
from itertools import product
from pathlib import Path
from nidus_ferox.engine import require,sha
ROOT=Path(__file__).resolve().parents[1]

def interval(v):
    require(isinstance(v,list) and len(v)==2 and all(type(x) is int for x in v) and v[0]<=v[1], 'invalid interval')
    return v

def load():
    return json.loads((ROOT/'examples/lot54/historical.json').read_text())

def reconstruct(data):
    require(data.get('synthetic') is True,'synthetic corpus required')
    features=data['features']; records=data['records']; ids={r['id']:r for r in records}
    require(len(ids)==len(records) and len(set(features))==len(features),'duplicate ID')
    for r in records:
        w=interval(r['witness']); c=r['composition']
        if c is not None: require(interval(c)[1]<=w[0],'composition after witness or chronology ambiguous')
        require(r['medium'] in ('written','oral_recording','material'),'medium')
        require(all(f in features and type(v) is bool for f,v in r['observations'].items()),'unknown feature or nonboolean')
        for p in r['parents']:
            require(p in ids and p!=r['id'] and interval(ids[p]['witness'])[1]<w[0],'unresolved or unordered parent')
    def roots(r):
        return sorted(set(x for p in r['parents'] for x in roots(ids[p]))) if r['parents'] else [r['id']]
    rows=[]
    for f in features:
        pos=[r for r in records if r['observations'].get(f) is True]
        neg=[r for r in records if r['observations'].get(f) is False]
        earliest=min(pos,key=lambda r:r['witness'][0]) if pos else None
        rows.append({'feature':f,'positive':[r['id'] for r in pos],'negative':[r['id'] for r in neg], 'unknown':[r['id'] for r in records if f not in r['observations']], 'documentary_roots_not_feature_origins':sorted(set(x for r in pos for x in roots(r))), 'earliest_witness':None if earliest is None else {'id':earliest['id'],'interval':earliest['witness']},'roots_attesting_feature':[r['id'] for r in pos if not r['parents']], 'origin':'UNKNOWN','independence':'NOT_ESTABLISHED'})
    # Conditional inverse problem: one hypothetical common feature set. No ancestry is inferred.
    hypotheses=[]
    for cap in (0,1,len(features)):
        compatible=[]
        for bits in product((False,True),repeat=len(features)):
            ancestor={f for f,b in zip(features,bits) if b}
            if all(len({f for f,v in r['observations'].items() if v}-ancestor)<=cap for r in records):
                compatible.append(sorted(ancestor))
        hypotheses.append({'max_additions_per_witness':cap,'candidate_ancestors':compatible,'count':len(compatible),'assumption':'hypothetical common ancestor; arbitrary losses; additions bounded independently per witness; not a transmission-tree fit'})
    return {'schema':'genealogia_historica.report.v1','source_sha256':sha(data),'synthetic':True,'records':records,'features':rows,'conditional_ancestral_sets':hypotheses,'residues':[{'kind':'ORAL_PREHISTORY_UNDATED','record':'oral_C'},{'kind':'ANCESTRAL_COHERENCE_NOT_ESTABLISHED','scope':'union of attestations is not a single ancestral tradition'}]}

def run():return reconstruct(load())
