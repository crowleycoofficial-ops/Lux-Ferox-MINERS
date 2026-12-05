"""Weekly catalogue of public bibliographic identifiers and collection metrics."""
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Lux_Ferox_MINERS_v22.0"))
from deep_mining.adapters import BASE, parse, url_for
from mining.engine import http_fetch

ROOT = Path(__file__).resolve().parents[1] / "observatory"
QUERIES = {"github": "waste heat recovery", "arxiv": 'all:"waste heat recovery"',
           "softwareheritage": "heat-exchanger", "internetarchive": '"waste heat recovery"'}
DEFAULT_QUERY = "industrial waste heat recovery"

def write_json(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    tmp.replace(path)

def collect():
    ROOT.mkdir(exist_ok=True)
    file = ROOT / "registry.json"
    registry = json.loads(file.read_text()) if file.exists() else {}
    results = []
    at = datetime.now(timezone.utc).isoformat()
    for source in BASE:
        query = QUERIES.get(source, DEFAULT_QUERY)
        url = url_for(source, query, 3, 1)
        known = registry.setdefault(source, {})
        result = dict(source=source, query=query, url=url, received=None, added=0, http=None)
        try:
            status, _, body = http_fetch(url, {}, 15)
            result["http"] = status
            if status != 200:
                result["status"] = "http_error"
            else:
                rows, _ = parse(source, body)
                if len(rows) > 3:
                    raise ValueError("provider exceeded requested page size")
                digest = hashlib.sha256(body).hexdigest()
                result.update(received=len(rows), status="ok", sha256=digest)
                for row in rows:
                    if row["route"] != "ore":
                        continue
                    key = row["identifier"] or row["locator"]
                    if key not in known:
                        known[key] = dict(locator=row["locator"], first_seen=at, response_sha256=digest)
                        result["added"] += 1
        except (ValueError, KeyError, TypeError, OSError, AttributeError) as error:
            result["status"] = type(error).__name__
        result["total"] = len(known)
        results.append(result)
    write_json(file, registry)
    write_json(ROOT / "latest.json", dict(schema=1, collected_at=at, sources=results,
               run_id=os.environ.get("GITHUB_RUN_ID"), total=sum(map(len, registry.values()))))

if __name__ == "__main__":
    collect()
