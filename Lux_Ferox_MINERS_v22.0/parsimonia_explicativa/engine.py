"""Compare sufficient descriptions, counting scalar input slots, not runtime."""
from fractions import Fraction as F
from abductio.engine import MODELS,aggregate

def run(historical,extension):
    out=[]
    for m in MODELS:
        rows=historical['rows']+extension['rows'];app=[r for r in rows if r['predictions'][m] is not None]
        slots=sum(0 if m=='zero' else sum(r['sizes'])*(len(r['sizes'])-1 if m=='pairwise' else 1) for r in app)
        out.append({'model':m,'input_slots':slots,'applicable':len(app),'exact':sum(r['predictions'][m]['matrix_exact'] for r in app),'max_error':str(max((F(r['predictions'][m]['error_norm']) for r in app),default=F(0)))})
    witness=next(r for r in extension['rows'] if not r['predictions']['pooled']['matrix_exact'])
    return {'schema':'parsimonia.explanatory.v1','models':out,'pooled_counterexample':witness,'scope':'slot counts exclude topology, partition metadata, computation and encoding overhead; not minimum description length'}
