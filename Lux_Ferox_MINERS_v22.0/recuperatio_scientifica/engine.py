"""Recover specific historical thermal residues, not an arbitrary document executor."""
import json
from pathlib import Path
from fractions import Fraction as F
from nidus_ferox.engine import sha
from geminus_digitalis import engine as g
from invariantia_physica import engine as inv
from certitudo_numerica import engine as c
from resolutio_multiscala import engine as res
SOURCES=((90,'deeptech'),(93,'hybrid'),(96,'resolution'))
KINDS={'SURROGATE_ERROR','RANGE_VIOLATION','CONSERVATIVE_BOUND','CONSTRAINED_ACCURACY_FAILURE','REFERENCE_FALLBACK'}

def archived():
    root=Path(__file__).resolve().parents[1]
    return {n:json.loads((root/f'examples/lot{n}/REPORT.json').read_text())['report'] for n,_ in SOURCES}

def run(reports=None):
    reports=archived() if reports is None else reports
    coef=g.fit(); rows=[]; deferred=[]
    for lot,section in SOURCES:
        report=reports[lot]
        for item in report[section]['residues']:
            ident={'lot':lot,'report_sha256':sha(report),'residue_sha256':sha(item),'kind':item['kind']}
            if item['kind'] not in KINDS:
                deferred.append({**ident,'status':'LIMITATION_NOT_EXPERIMENT'});continue
            for case in item['cases']:
                name,p=(case['geometry'],case['profile']) if isinstance(case,dict) else case
                n,e=c.geometry(name);v=g.initial(n,p);ref=g.reference(v,e)
                legacy=g.predict(v,e,coef);coarse=inv.constrained(v,e);ll=g.lap(g.lap(v,e),e)
                err=lambda y:max(abs(a-b) for a,b in zip(y,ref))
                k=item['kind']
                if k=='SURROGATE_ERROR': ok=err(legacy)>c.TOL
                elif k=='RANGE_VIOLATION':ok=not inv.checks(v,legacy,e)['range_preserved']
                elif k=='CONSERVATIVE_BOUND':ok=err(coarse)<=c.TOL and max(map(abs,ll))/16>c.TOL
                elif k=='CONSTRAINED_ACCURACY_FAILURE':ok=err(coarse)>c.TOL
                else:ok=res.select(name,p)[1]==8
                rows.append({**ident,'geometry':name,'profile':p,'reproduced':ok,'legacy_error_exact':str(err(legacy)),'four_step_error_exact':str(err(coarse)),'four_step_certified':max(map(abs,ll))/16<=c.TOL})
    return {'schema':'recuperatio.fixed.v1','cases':rows,'deferred':deferred,'reproduced':sum(r['reproduced'] for r in rows),'distinct_cases':len({(r['geometry'],r['profile']) for r in rows}),'physical_validation':False}
