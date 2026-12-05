"""Lot 210: explicit offline entry points for the consolidated package."""
from convergentia_finalis.engine import MagnumWorld, REPORT, CATALOG
from pathlib import Path
from auditio_universalis.engine import audit_manifest
import json
from functools import lru_cache
CHAIN=('run_graph','run_substrates','run_twin','run_hybrid','run_resolution','run_crucis','run_synthesis102','run_composita105','run_universitas108','run_morphismus111','run_ignis114','run_polyphonia117','run_pressio120','run_dynamica123','run_discontinuitas126','run_abductio129','run_causal132','run_exploratio135','run_robustitas138','run_plasticitas141','run_metacognitio144','run_reflexiva147','run_epistemologia150','run_praxis153','run_realisatio156','run_industrialisatio159','run_organum162','run_vita165','run_evolutio168','run_architectura171','run_integratio174','run_stabilitas177')
def demo(path, progress=None, deep=True):
    path=Path(path)
    if path.exists():raise ValueError('demo requires a new database; use resume for an existing world')
    w=MagnumWorld(path);head=w.init(36)
    for name,args in [('advance',('seed',)),('advance',('extend',))]+[(n,()) for n in CHAIN]:
        q=getattr(w,name)('main',head,*args);head=q['head']
        if progress:progress(name)
    first=w.run_convergentia208('main',head);w=MagnumWorld(path);second=w.run_convergentia208('main',first['head']);assert second['reused'] and second['head']==first['head']
    integrity=w.verify_convergentia208(verify_history=deep)
    return dict(schema='magnum210.demo.v1',receipt=first,repeat=second,integrity=integrity,physical_validation=False,actual_approval=False)
