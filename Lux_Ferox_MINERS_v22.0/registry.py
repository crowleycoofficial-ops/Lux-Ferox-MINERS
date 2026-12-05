"""Registre local de collecte; aucune acquisition réseau ni exécution de sources."""
import argparse, hashlib, json, sqlite3, sys
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
ROOT = Path(__file__).resolve().parent
SCHEMA = json.loads((ROOT / "shared/batch.schema.json").read_text(encoding="utf-8"))

def canonical(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")

def digest(x):
    return hashlib.sha256(x).hexdigest()

def no_duplicates(pairs):
    d = {}
    for k, v in pairs:
        if k in d: raise ValueError(f"Clé JSON dupliquée: {k}")
        d[k] = v
    return d

def load(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicates, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))

def validate(x):
    Draft202012Validator(SCHEMA, format_checker=FormatChecker()).validate(x)
    for r in x["records"]:
        if r["evidence_status"] == "refuted" and r["route"] == "candidate":
            raise ValueError("Affirmation réfutée interdite dans candidate")
    canonical(x)
    return x

def connect(store):
    store = Path(store); store.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(store / "registry.sqlite3")
    c.execute("PRAGMA foreign_keys=ON")
    c.executescript("""CREATE TABLE IF NOT EXISTS batches(id TEXT PRIMARY KEY, raw BLOB NOT NULL);
    CREATE TABLE IF NOT EXISTS records(id TEXT PRIMARY KEY, route TEXT NOT NULL, payload BLOB NOT NULL);
    CREATE TABLE IF NOT EXISTS links(batch_id TEXT REFERENCES batches(id), position INTEGER, record_id TEXT REFERENCES records(id), PRIMARY KEY(batch_id, position));""")
    return c

def ingest(raw, store):
    batch = validate(load(raw)); bid = digest(raw)
    c = connect(store)
    try:
        with c:
            c.execute("INSERT OR IGNORE INTO batches VALUES (?,?)", (bid,raw))
            for i,r in enumerate(batch["records"]):
                b=canonical(r); rid=digest(b)
                c.execute("INSERT OR IGNORE INTO records VALUES (?,?,?)", (rid,r["route"],b))
                c.execute("INSERT OR IGNORE INTO links VALUES (?,?,?)",(bid,i,rid))
        return bid
    finally: c.close()

def stats(store):
    c=connect(store)
    try:
        return {"batches":c.execute("SELECT count(*) FROM batches").fetchone()[0],"records":c.execute("SELECT count(*) FROM records").fetchone()[0],"links":c.execute("SELECT count(*) FROM links").fetchone()[0],"routes":dict(c.execute("SELECT route,count(*) FROM records GROUP BY route"))}
    finally: c.close()

def export(store,route):
    c=connect(store)
    try:
        rows=c.execute("SELECT id,payload FROM records WHERE route=? ORDER BY id",(route,))
        return [{"record_id":rid,"record":load(raw)} for rid,raw in rows]
    finally: c.close()

def verify(store):
    c=connect(store); errors=[]
    try:
        for bid,raw in c.execute("SELECT id,raw FROM batches"):
            if digest(raw)!=bid: errors.append(f"batch hash {bid}")
            try:
                x=validate(load(raw)); expected=[(i,digest(canonical(r))) for i,r in enumerate(x['records'])]
                actual=c.execute("SELECT position,record_id FROM links WHERE batch_id=? ORDER BY position",(bid,)).fetchall()
                if expected!=actual: errors.append(f"links {bid}")
            except Exception: errors.append(f"invalid batch {bid}")
        for rid,route,raw in c.execute("SELECT id,route,payload FROM records"):
            try:
                if digest(raw)!=rid or load(raw)['route']!=route: errors.append(f"record {rid}")
            except Exception: errors.append(f"invalid record {rid}")
        if c.execute("PRAGMA foreign_key_check").fetchall(): errors.append("foreign keys")
        return errors
    finally: c.close()

def main():
    p=argparse.ArgumentParser(); subs=p.add_subparsers(dest='cmd',required=True)
    for name in ['validate','ingest','stats','export','verify']:
        q=subs.add_parser(name)
        if name in ['validate','ingest']: q.add_argument('file',type=Path)
        if name!='validate': q.add_argument('--store',type=Path,required=True)
        if name=='export': q.add_argument('--route',choices=['candidate','residue','quarantine'],required=True)
    a=p.parse_args()
    try:
        if a.cmd=='validate': validate(load(a.file.read_bytes())); result={'valid':True}
        elif a.cmd=='ingest': result={'batch_id':ingest(a.file.read_bytes(),a.store)}
        elif a.cmd=='stats': result=stats(a.store)
        elif a.cmd=='export': result=export(a.store,a.route)
        else:
            errors=verify(a.store); print(json.dumps({'valid':not errors,'errors':errors})); return int(bool(errors))
        print(json.dumps(result,ensure_ascii=False,indent=2)); return 0
    except Exception as e: print(str(e),file=sys.stderr); return 1
if __name__=='__main__': sys.exit(main())
