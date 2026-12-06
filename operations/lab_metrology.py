"""Offline quality review for scalar laboratory measurements.

No sensor acquisition, operational surveillance, target reconstruction, or
automatic acceptance of a physical claim is implemented.
"""
import math
from collections import Counter
from datetime import date
from operations.claim_audit import audit as claim_audit, identifier, require, nonempty, day

# Restricted to ordinary bench-laboratory quantities. Affine conversions are
# applied to values, while uncertainty and resolution use scale alone.
UNITS={
    "kg":("mass",1.0,0.0),"g":("mass",1e-3,0.0),"mg":("mass",1e-6,0.0),
    "K":("temperature",1.0,0.0),"degC":("temperature",1.0,273.15),
    "L":("volume",1.0,0.0),"mL":("volume",1e-3,0.0),"uL":("volume",1e-6,0.0),
}
FLAGS={"saturation-reported","missing-data","artifact-suspected","environment-unrecorded","method-deviation"}
MAX_RECORDS=2000

def number(x,nonnegative=False):
    require(type(x) in (int,float) and math.isfinite(x),"Finite numeric value required")
    require(abs(x)<=1e100 and (not nonnegative or x>=0),"Numeric value outside supported range")
    return float(x)
def unit(x):
    require(isinstance(x,str) and x in UNITS,"Unsupported laboratory unit")
    return UNITS[x]
def quantity(value,u,delta=False):
    dim,scale,offset=unit(u)
    return number(value)*scale+(0.0 if delta else offset)
def citation(c,sources):
    require(isinstance(c,dict) and set(c)=={"source_id","locator"} and c["source_id"] in sources and nonempty(c["locator"]),"Traceable citation required")
def audit(data):
    require(isinstance(data,dict) and set(data)=={"schema","sources","measurements"} and data["schema"]=="lf.skywatch.lab-metrology.v1","Invalid envelope")
    require(isinstance(data["measurements"],list) and len(data["measurements"])<=MAX_RECORDS,"Measurement limit")
    claim_audit({"schema":"lf.skywatch.claims.v1","sources":data["sources"],"claims":[]})
    sources={x["id"] for x in data["sources"]}
    seen=set();rows=[]
    for m in data["measurements"]:
        require(isinstance(m,dict) and set(m)=={"id","quantity","value","unit","resolution","uncertainty","measurement_date","calibration","citation","limitations","reported_flags"},"Invalid measurement fields")
        key=identifier(m["id"]);require(key not in seen,"Duplicate measurement");seen.add(key)
        dim,scale,offset=unit(m["unit"]);require(m["quantity"]==dim,"Dimension mismatch")
        val=quantity(m["value"],m["unit"])
        require(val>=0,"Negative absolute laboratory quantity")
        day(m["measurement_date"]);citation(m["citation"],sources)
        require(isinstance(m["limitations"],list) and m["limitations"] and all(map(nonempty,m["limitations"])),"Explicit limitations required")
        rf=m["reported_flags"];require(isinstance(rf,list) and all(isinstance(x,str) and x in FLAGS for x in rf) and len(set(rf))==len(rf),"Invalid reported flags")
        flags=list(rf)
        resolution=None
        if m["resolution"] is None:flags.append("resolution-unknown")
        else:
            resolution=number(m["resolution"],True)*scale
            require(resolution>0,"Resolution must be positive")
        uncertainty=None;kind="unknown";factor=None
        u=m["uncertainty"]
        if u is None:flags.append("uncertainty-unknown")
        else:
            require(isinstance(u,dict) and set(u)=={"kind","value","unit","coverage_factor","citation"},"Invalid uncertainty")
            require(unit(u["unit"])[0]==dim,"Uncertainty dimension mismatch")
            citation(u["citation"],sources);kind=u["kind"]
            require(kind in {"standard","expanded"},"Unsupported uncertainty convention")
            uncertainty=number(u["value"],True)*unit(u["unit"])[1]
            if kind=="expanded":
                factor=number(u["coverage_factor"],True);require(factor>0,"Positive coverage factor required")
            else:require(u["coverage_factor"] is None,"Coverage factor only for expanded uncertainty")
            if uncertainty==0:flags.append("zero-uncertainty-review")
        c=m["calibration"];cal="unknown"
        if c is None:flags.append("calibration-not-documented")
        else:
            require(isinstance(c,dict) and set(c)=={"date","valid_until","citation"},"Invalid calibration record")
            citation(c["citation"],sources);day(c["date"]);day(c["valid_until"])
            if c["date"] and c["valid_until"]:require(c["date"]<=c["valid_until"],"Reversed calibration validity")
            if not all((c["date"],c["valid_until"],m["measurement_date"])):
                flags.append("calibration-date-incomplete");cal="incomplete"
            elif not c["date"]<=m["measurement_date"]<=c["valid_until"]:
                flags.append("outside-declared-calibration-window");cal="outside-declared-window"
            else:cal="within-declared-window"
        rows.append(dict(id=key,quantity=dim,normalized_value=val,normalized_unit={"mass":"kg","temperature":"K","volume":"L"}[dim],
                         normalized_resolution=resolution,normalized_uncertainty=uncertainty,uncertainty_kind=kind,
                         coverage_factor=factor,calibration_status=cal,review_flags=sorted(flags),
                         status="review-required" if flags else "no-structural-discrepancy-detected"))
    return dict(schema="lf.skywatch.lab-metrology-audit.v1",measurement_count=len(rows),measurements=rows,
                review_flags=dict(Counter(f for x in rows for f in x["review_flags"])),
                scope="Scalar laboratory metadata and unit checks only; no calibration authentication, confidence interval inference, signal classification, or verification of physical truth. No operational sensor analysis.")
