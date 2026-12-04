"""Curated, falsifiable claims over four frozen benchmark files; no automatic truth ranking."""
from memoria_scientifica import engine as m
from nidus_ferox.engine import sha,require
S='spatial_veritas/BENCHMARK_OFFLINE.json';A='adaptatio/BENCHMARK_OFFLINE.json';M='morphometria/BENCHMARK_OFFLINE.json';G='morphogenesis_ii/BENCHMARK_OFFLINE.json'
def evidence(name,path):
    v=m.pointer(m.load(name),path);return m.reference(name,path,v)
def run(index):
    require(index['schema']=='memoria_scientifica.index.v1','wrong index')
    sources={x['source']['file'] for x in index['documents']};require({S,A,M,G}<=sources,'missing corpus')
    growth=m.pointer(m.load(S),'/report/metrics/mode4_growth')
    fields=m.load(M)['fields']; comp=m.load(A)['fields']; visuals=m.load(G)['visuals']
    claims=[
      ('E46-01','Mode 4: positive growth on grid 24, negative in continuum','SUPPORTED' if growth['24']>0>growth['continuum'] else 'CONTRADICTED',[evidence(S,'/report/metrics/mode4_growth')],'Linear model only; not global nonlinear stability.'),
      ('E46-02','Dominant spectral power fraction above 0.99 implies positive continuum linear growth in this bank','CONTRADICTED' if fields[2]['source']['dominant_power_fraction']>.99 and growth['continuum']<0 else 'INCONCLUSIVE',[evidence(M,'/fields/2/source'),evidence(S,'/report/metrics/mode4_growth')],'Counterexample within the fixed model, not a universal proof.'),
      ('E46-03','Interpolation reduces unique stored sample count for mode 2','SUPPORTED' if comp[0]['compression']['unique_points']<comp[0]['compression']['uniform_points'] else 'CONTRADICTED',[evidence(A,'/fields/0/compression/unique_points'),evidence(A,'/fields/0/compression/uniform_points')],'Count only; not encoded bytes or solver cost.'),
      ('E46-04','The visual polylines have established physical material performance','NOT_ESTABLISHED',[evidence(G,'/physical_validation'),evidence(G,'/residues/0')],'No physical measurements; absence of evidence is not contradiction.'),
      ('E46-05','All three exported dominant modes have positive continuum linear growth','CONTRADICTED' if not all(x['continuum_linear_instability'] for x in visuals) else 'SUPPORTED',[evidence(G,'/visuals/2/continuum_linear_instability'),evidence(S,'/report/metrics/mode4_growth')],'Only these three modes and this linearization.')]
    rows=[{'id':i,'claim':c,'status':s,'evidence':e,'scope':l,'physical_validation':False} for i,c,s,e,l in claims]
    return {'schema':'episteme.report.v1','index_sha256':sha(index),'claims':rows,'physical_validation':False}
