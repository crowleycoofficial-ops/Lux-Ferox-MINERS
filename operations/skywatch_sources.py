"""SKYWatch source typing. Public discovery is not evidence promotion."""
import json
from pathlib import Path
from urllib.parse import urlsplit

LAYERS={"physical","technology","institutional","information","methodology"}
KINDS={"institutional-publication","institutional-statement","aggregate-report","archive-catalogue"}
HOSTS={"science.nasa.gov","www.cnes-geipan.fr","www.aaro.mil","www.dia.mil"}
PATH=Path(__file__).resolve().parents[1]/"observatory"/"skywatch"/"public-sources.json"
SEARCHES=(
    ("crossref","information-mediation","science communication framing uncertainty unidentified aerial phenomena"),
    ("openalex","information-mediation","media framing scientific uncertainty source credibility"),
    ("crossref","observation-methodology","astronomical transient observation measurement uncertainty reproducibility"),
    ("openalex","institutional-provenance","government records archival provenance source criticism"),
)
def validate(payload):
    if set(payload)!={"schema","scope","records"} or payload["schema"]!="lf.skywatch.public-sources.v1":
        raise ValueError("Unexpected schema")
    seen=set()
    for x in payload["records"]:
        if set(x)!={"id","publisher","title","url","layer","kind","visibility","status","claim_validation"}:
            raise ValueError("Unexpected source fields")
        u=urlsplit(x["url"])
        if u.scheme!="https" or u.netloc not in HOSTS or u.query or u.fragment:
            raise ValueError("Not a public institutional URL")
        if x["id"] in seen or x["layer"] not in LAYERS or x["kind"] not in KINDS:
            raise ValueError("Duplicate or invalid source type")
        if (x["visibility"],x["status"],x["claim_validation"])!=("public","SOURCE_POINTER_ONLY","not-assessed"):
            raise ValueError("No private sources or evidence promotion")
        seen.add(x["id"])
    return len(seen)
if __name__=="__main__":
    print("Validated public source pointers:",validate(json.loads(PATH.read_text(encoding="utf-8"))))
