"""Witnesses for ambiguity of fixed representations."""
from paradigma.engine import groups,MODELS

def run(old,new):
    rows=[]
    for model in MODELS:
        for sig,cs in sorted(groups(old+new,model).items()):
            yes=next((c for c in cs if c['commutes']),None);no=next((c for c in cs if not c['commutes']),None)
            if yes is None or no is None:continue
            rows.append({'model':model,'signature':repr(sig),'commuting':{k:yes[k] for k in ('id','n','edges','defect')},'noncommuting':{k:no[k] for k in ('id','n','edges','defect','witness')}})
    return {'schema':'anomalia.fixed.v1','witnesses':rows,'scope':'opposite truth values within a signature exclude exact deterministic classification from that signature alone'}
