"""Hard interventions replace only the chosen structural equation."""
from causalitas.engine import MODELS,distribution,marginal,encode

def run():
    rows={}
    for m in MODELS:
        dx=[distribution(m,do_x=i) for i in (0,1)];dy=[distribution(m,do_y=i) for i in (0,1)]
        rows[m]={'do_x':[encode(d) for d in dx],'do_y':[encode(d) for d in dy],
                 'ace_x_to_y':str(marginal(dx[1],1)-marginal(dx[0],1)),
                 'ace_y_to_x':str(marginal(dy[1],0)-marginal(dy[0],0))}
    return {'schema':'interventio.fixed.v1','rows':rows,'single_target_interventions':16,'interventional_classes':len({(tuple(tuple(x.items()) for x in v['do_x']),tuple(tuple(y.items()) for y in v['do_y'])) for v in rows.values()})}
