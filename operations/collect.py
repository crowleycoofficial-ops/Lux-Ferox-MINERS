"""Weekly catalogue of public bibliographic identifiers and collection metrics."""
import hashlib
import json
import os
import sys
import time
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Lux_Ferox_MINERS_v22.0"))
from deep_mining.adapters import BASE, parse, url_for
from mining.engine import http_fetch
from skywatch_sources import SEARCHES, PATH as SOURCE_PATH, validate as validate_sources

ROOT = Path(__file__).resolve().parents[1] / "observatory" / "skywatch"
# Search public catalogues for sources a reader can inspect and cite.
TOPICS = {
    "crossref": ("institutional-history", "military industrial complex history"),
    "internetarchive": ("intelligence-oversight", '"Church Committee"'),
    "openalex": ("intelligence-oversight", "history intelligence community congressional oversight"),
    "nasa": ("uap", "unidentified anomalous phenomena"),
    "arxiv": ("underwater-platforms", 'all:"underwater glider"'),
    "zenodo": ("underwater-platforms", "autonomous underwater vehicle oceanography"),
    "hal": ("surface-platforms", "autonomous surface vehicle oceanography"),
    "europepmc": ("underwater-observation", "remotely operated vehicle marine ecology"),
    "github": ("documentary-methods", "archival metadata provenance"),
    "softwareheritage": ("documentary-methods", "openalex"),
}

# Rotate one scholarly catalogue through the platform classes each ISO week.
# Each query has its own cursor so a class resumes when its turn returns.
PLATFORM_SEARCHES = (
    ("uav", 'all:"unmanned aerial vehicle" AND all:"environmental monitoring"'),
    ("auv", 'all:"autonomous underwater vehicle" AND all:"ocean"'),
    ("usv", 'all:"unmanned surface vehicle" AND all:"ocean"'),
    ("uuv", 'all:"unmanned underwater vehicle" AND all:"survey"'),
    ("rov", 'all:"remotely operated vehicle" AND all:"marine"'),
    ("asv", 'all:"autonomous surface vehicle" AND all:"monitoring"'),
    ("glider", 'all:"underwater glider"'),
)

def collection_plan(now):
    for source in BASE:
        topic, query = TOPICS[source]
        if source == "arxiv":
            topic, query = PLATFORM_SEARCHES[((now.date().toordinal() - 1) // 7) % len(PLATFORM_SEARCHES)]
        yield source, topic, query, False
    for source, topic, query in SEARCHES:
        yield source, topic, query, True
    for topic, expression in PLATFORM_SEARCHES:
        query = expression.replace('all:', '').replace(' AND ', ' ').replace('"', '')
        yield "crossref", topic, query, True
        phrase = expression.split(" AND ")[0].removeprefix("all:")
        yield "zenodo", topic, f'{phrase} AND (dataset OR measurements OR observations)', True

def write_json(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    tmp.replace(path)

def collect():
    validate_sources(json.loads(SOURCE_PATH.read_text(encoding='utf-8')))
    ROOT.mkdir(exist_ok=True)
    file = ROOT / "registry.json"
    registry = json.loads(file.read_text()) if file.exists() else {}
    progress_file = ROOT / "progress.json"
    progress = json.loads(progress_file.read_text()) if progress_file.exists() else {}
    results = []
    now = datetime.now(timezone.utc)
    at = now.isoformat()
    platform_results = []
    method_results = []
    method_topics={topic for _,topic,_ in SEARCHES}
    deferred_sources = set()
    for source, topic, query, platform_search in collection_plan(now):
        if platform_search:
            time.sleep(BASE[source][1])
        bucket=method_results if topic in method_topics else (platform_results if platform_search else results)
        progress_key = f"{source}:{query}"
        state = progress.get(progress_key, {})
        page = state.get("page", 1)
        url = url_for(source, query, 3, page, state.get("cursor"))
        if source == "europepmc":
            parts = urlsplit(url)
            args = dict(parse_qsl(parts.query))
            args["resultType"] = "lite"
            url = urlunsplit(parts._replace(query=urlencode(args)))
        known = registry.setdefault(source, {})
        result = dict(source=source, topic=topic, query=query, url=url, received=None, added=0, http=None)
        if source in deferred_sources:
            result.update(status="deferred_after_rate_limit", total=len(known))
            bucket.append(result)
            continue
        try:
            status, _, body = http_fetch(url, {}, 40 if source == "europepmc" else 15)
            result["http"] = status
            if status != 200:
                result["status"] = "http_error"
                if status in (429, 503):
                    deferred_sources.add(source)
            else:
                rows, cursor = parse(source, body)
                if len(rows) > 3:
                    raise ValueError("provider exceeded requested page size")
                digest = hashlib.sha256(body).hexdigest()
                result.update(received=len(rows), status="ok", sha256=digest)
                for row in rows:
                    if row["route"] != "ore":
                        continue
                    key = row["identifier"] or row["locator"]
                    if key not in known:
                        known[key] = dict(title=row["title"], locator=row["locator"], topic=topic,
                                          query=query, pointer=row["pointer"], first_seen=at,
                                          response_sha256=digest, status="METADATA_ONLY")
                        result["added"] += 1
                    if topic in {code for code, _ in PLATFORM_SEARCHES}:
                        matches = known[key].setdefault("platform_queries", {})
                        matches.setdefault(topic, {"query": query, "first_seen": at, "response_sha256": digest, "pointer": row["pointer"]})
                more = len(rows) == 3 and page < 20 and (source != "europepmc" or cursor)
                progress[progress_key] = {"page": page + 1, "cursor": cursor} if more else {"page": 1}
        except (ValueError, KeyError, TypeError, OSError, AttributeError) as error:
            result["status"] = type(error).__name__
        result["total"] = len(known)
        bucket.append(result)
    for result in results:
        result["total"] = len(registry[result["source"]])
    write_json(progress_file, progress)
    write_json(file, registry)
    write_json(ROOT / "latest.json", dict(schema=1, campaign="skywatch", collected_at=at, sources=results, platform_searches=platform_results, methodology_searches=method_results,
               run_id=os.environ.get("GITHUB_RUN_ID"), total=sum(map(len, registry.values()))))

if __name__ == "__main__":
    collect()
