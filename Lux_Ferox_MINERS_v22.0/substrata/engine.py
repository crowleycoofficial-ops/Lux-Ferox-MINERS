"""Local capability registry; simulated arithmetic is not a hardware backend."""
from pathlib import Path
import platform,os

CATALOG=(('cpu_scalar','digital','executed'),('cpu_numpy','digital','executed'),('cpu_fixed_point','digital','emulated_arithmetic'),('gpu','digital','not_tested'),('analog','analog','not_tested'),('photonic','photonic','not_tested'),('neuromorphic','event_based','not_tested'),('quantum','quantum','not_tested'),('dna_storage','storage_only','not_tested'))

def run():
    return {'schema':'substrata.fixed.v1','catalog':[{'id':i,'family':f,'status':s} for i,f,s in CATALOG],'workload':'lot84 fixed scalar decay','hardware_equivalence_claim':False}

def probe():
    p=Path('/sys/class/powercap')
    paths=sorted(str(x) for x in p.glob('**/energy_uj') if x.is_file()) if p.is_dir() else []
    # No energy counters sampled. A visible path does not imply attribution or permission.
    return {'platform':platform.platform(),'python':platform.python_version(),'machine':platform.machine(),'logical_cpu_count':os.cpu_count(),'powercap_energy_paths':paths,'gpu_device_nodes':sorted(str(x) for x in Path('/dev').glob('nvidia*'))+sorted(str(x) for x in Path('/dev/dri').glob('renderD*')),'energy_measurement':'NOT_MEASURED'}
