"""Complementary scalar observation on finite decorative geometry."""
from cognitio_geometrica import engine as geo
from inversio.engine import catalog,invert
from representatio.engine import metrics,signature

def run():
    obs=geo.autocorrelation(geo.A)[:7];p=invert(obs);rows=[]
    for n in ('autocorrelation','cardinality','max_gap','gap_multiset'):
        names=('autocorrelation',) if n=='autocorrelation' else ('autocorrelation',n)
        m=metrics(names);m['ambiguous_pair_observations']=[{'points':list(x),'value':list(signature(x,n))} for x in p];rows.append(m)
    # Deliberately retain measurement ambiguity with integer intervals.
    exact=[{'observed_max_gap':k,'candidates':[list(x) for x in p if signature(x,'max_gap')[0]==k]} for k in range(1,10)]
    noisy=[{'observed_max_gap':k,'absolute_error_bound':1,'candidates':[list(x) for x in p if abs(signature(x,'max_gap')[0]-k)<=1]} for k in (5,6)]
    return {'schema':'complementaritas.report.v1','rows':rows,'exact_readings':exact,'bounded_error_readings':noisy,'all_classes':len(catalog()),'residues':[{'kind':'COMPLEMENTARY_OBSERVATION_NOISE','scope':'one-position error can preserve ambiguity even when exact max gap resolves it'},{'kind':'FINITE_CATALOG_ONLY','scope':'no claim of general inverse uniqueness or archaeological validation'}]}
