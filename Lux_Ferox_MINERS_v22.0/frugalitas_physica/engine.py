"""Energy accounting scenarios only: no measured power or hardware efficiency claim."""
from fractions import Fraction as F
import math
from nidus_ferox.engine import require

POWERS=(5,20,50)

def scenario(wall_us,qualified):
    require(type(wall_us) in (float,int) and math.isfinite(wall_us) and 0<=wall_us<=1e9,'invalid time')
    require(type(qualified) is int and 0<=qualified<=18,'invalid qualified count')
    return [{'assumed_watts':p,'illustrative_batch_mJ':p*wall_us/1000,'illustrative_mJ_per_qualified_output':p*wall_us/1000/qualified if qualified else None} for p in POWERS]

def run():
    return {'schema':'frugalitas.fixed.v1','energy_measured':False,'energy_status':'NOT_MEASURED','formula':'E=P*t; conditional constant power only','assumed_power_watts':list(POWERS),'example_1ms':scenario(1000,18),'scope':'No power, cooling, storage, network or lifecycle measurement; not a device efficiency ranking.'}

def estimate(timing,report):
    counts={'exact_power':18,**{r['method']:r['qualified_outputs'] for r in report['results']}}
    return {'schema':'frugalitas.scenarios.v1','status':'HYPOTHETICAL_NOT_MEASURED','methods':{k:scenario(v['median_wall_us'],counts[k]) for k,v in timing['results'].items()}}
