"""Offline maintenance decision only: no inventory mutation or actuation."""
from therapeutica_technica.engine import options,run as prior

def choose(wear,rate,stock,raw,shop,proof,budget,horizon):
    choices=options(wear,rate,stock,raw,shop,proof,budget,horizon)
    best=min((c for c in choices if not c['blocked']),key=lambda c:(-c['guaranteed_service_h'],c['cost_eur'],c['raw_g_used'],c['delay_h'],c['mode']))
    return {**best,'stock_after_projected':stock-best['spares_used'],'raw_g_after_projected':raw-best['raw_g_used'],'status':'full' if best['guaranteed_service_h']==horizon else 'partial' if best['guaranteed_service_h'] else 'none','execution_authorized':False}

def run():
    rows=[]
    for x in prior()['rows']:
        d=choose(x['wear'],(1,3),x['stock'],x['raw_g'],x['shop'],x['proof'],x['budget'],24)
        rows.append({**{k:v for k,v in x.items() if k!='options'},**d})
    return {'schema':'autonomia183.v1','rows':rows,'physical_validation':False}
