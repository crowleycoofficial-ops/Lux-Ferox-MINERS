"""Explicit partial predictions for four mathematical hypotheses, fixed corpus only."""
from itertools import combinations
from heterodoxia.engine import HYPOTHESES

PAIRS=tuple(combinations(HYPOTHESES,2))
def predictions(c):
    n=c['n'];h=n//2;cross=[sum(i in e and e[0]//h!=e[1]//h for e in c['edges']) for i in range(n)]
    equitable=len(set(cross[:h]))==len(set(cross[h:]))==1
    f=c['features']
    return dict(zip(HYPOTHESES,(True,True if f['connected'] else None,False if not f['regular'] else None,equitable)))

def evaluate(c):
    p=predictions(c);actual=c['commutes']
    refuted=[k for k,v in p.items() if v is not None and v!=actual]
    conflicts=['|'.join((a,b)) for a,b in PAIRS if p[a] is not None and p[b] is not None and p[a]!=p[b]]
    if set(refuted)!=set(c['refutes']):raise ValueError('hypothesis prediction mismatch')
    return {'id':c['id'],'n':c['n'],'predictions':p,'actual':actual,'refuted':refuted,'conflicts':conflicts,'witness':c['witness']}

def run(source):
    rows=[evaluate(c) for c in source['cases']]
    return {'schema':'agon.fixed.v1','cases':rows,'pairs':[{'pair':'|'.join(pair),'discriminating_cases':sum('|'.join(pair) in r['conflicts'] for r in rows)} for pair in PAIRS], 'scope':'opposite predictions discriminate; abstention is not an opposite prediction; no physical validation'}
