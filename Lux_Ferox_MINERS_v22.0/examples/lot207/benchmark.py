"""Run from archive root: python -m examples.lot207.benchmark."""
from itertools import product,combinations
from collections import Counter
from pathlib import Path
import json
from designatio_experimenti.engine import HYPOTHESES,EXPERIMENTS
from inventio_scientifica.engine import gaps,catalog
from circuitus_epistemicus.engine import session,external_review
from autonomia_scientifica.engine import run,verify_report
ROOT=Path(__file__).resolve().parents[2]
def write(p,x): (ROOT/p).write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def main():
    avail=(tuple(EXPERIMENTS),('idle','low','reference'))
    gs=[gaps(h,b,a) for n in range(2,5) for h in combinations(HYPOTHESES,n) for b in ((2,2,3),(4,3,8)) for a in avail]
    ss=[session(h,b,a) for h,b,a in product(HYPOTHESES,((2,2,3),(4,3,8)),avail)]
    external=[external_review(HYPOTHESES,'high',y,2,i) for y,i in product((20,40,80,90,999),(False,True))]
    rows=run(); summary={'schema':'autonomia207.benchmark.v1','gap_cases':len(gs),'science_sessions':len(ss),'science_status':dict(Counter(s['status'] for s in ss)),'external_reviews':len(external),'scenarios':len(rows),'routes':dict(Counter(r['route'] for r in rows)),'batch_units':dict(Counter(r['batch']['winner']['totals']['units'] for r in rows if r['batch'])),'verified_reports':sum(verify_report(r) for r in rows),'physical_validation':False}
    write('inventio_scientifica/BENCHMARK_OFFLINE.json',{'catalog':catalog(),'cases':gs});write('circuitus_epistemicus/BENCHMARK_OFFLINE.json',{'sessions':ss,'external_reviews':external});write('autonomia_scientifica/BENCHMARK_OFFLINE.json',rows);write('examples/lot207/REPORT_OFFLINE.json',summary);print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
