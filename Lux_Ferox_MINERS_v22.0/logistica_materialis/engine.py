"""Local SQLite reservation ledger; integers in resource-specific units."""
import sqlite3,json
from contextlib import contextmanager,closing

def quantities(q):
    if not isinstance(q,dict) or not q or any(not isinstance(k,str) or not k or type(v) is not int or v<=0 for k,v in q.items()): raise ValueError('invalid quantities')
    return q
class Ledger:
    def __init__(self,path):
        self.path=str(path)
        with self.tx() as c:
            c.execute('CREATE TABLE IF NOT EXISTS stock (resource TEXT PRIMARY KEY, qty INTEGER NOT NULL CHECK(qty>=0))')
            c.execute("CREATE TABLE IF NOT EXISTS reservations (id TEXT PRIMARY KEY, payload TEXT NOT NULL, state TEXT NOT NULL CHECK(state IN ('reserved','released','consumed')))")
    @contextmanager
    def tx(self):
        with closing(sqlite3.connect(self.path,timeout=10)) as c:
            with c:
                c.execute('BEGIN IMMEDIATE'); yield c
    def seed(self,q):
        quantities(q)
        with self.tx() as c:
            if c.execute('SELECT 1 FROM stock LIMIT 1').fetchone(): raise ValueError('already initialized')
            c.executemany('INSERT INTO stock VALUES (?,?)',q.items())
    @staticmethod
    def snapshot(c):
        onhand=dict(c.execute('SELECT resource,qty FROM stock')); reserved={k:0 for k in onhand}
        for (p,) in c.execute("SELECT payload FROM reservations WHERE state='reserved'"):
            for k,v in json.loads(p).items(): reserved[k]+=v
        return {k:{'on_hand':v,'reserved':reserved[k],'available':v-reserved[k]} for k,v in sorted(onhand.items())}
    def inventory(self):
        with self.tx() as c: return self.snapshot(c)
    def reserve(self,rid,q):
        quantities(q)
        if not isinstance(rid,str) or not rid: raise ValueError('invalid id')
        payload=json.dumps(q,sort_keys=True)
        with self.tx() as c:
            old=c.execute('SELECT payload,state FROM reservations WHERE id=?',(rid,)).fetchone()
            if old:
                if old[0]!=payload: raise ValueError('id conflict')
                return old[1]
            s=self.snapshot(c)
            if any(v>s.get(k,{}).get('available',0) for k,v in q.items()): return 'insufficient'
            c.execute('INSERT INTO reservations VALUES (?,?,?)',(rid,payload,'reserved')); return 'reserved'
    def finish(self,rid,state):
        if state not in ('released','consumed'): raise ValueError('invalid state')
        with self.tx() as c:
            old=c.execute('SELECT payload,state FROM reservations WHERE id=?',(rid,)).fetchone()
            if not old: raise KeyError(rid)
            if old[1]==state: return state
            if old[1]!='reserved': raise ValueError('terminal reservation')
            if state=='consumed':
                for k,v in json.loads(old[0]).items(): c.execute('UPDATE stock SET qty=qty-? WHERE resource=?',(v,k))
            c.execute('UPDATE reservations SET state=? WHERE id=?',(state,rid)); return state
