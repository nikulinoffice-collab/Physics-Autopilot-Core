"""Qualification-only bounded audio repair controller. No release authority."""
import math
from physics_autopilot.core.contracts import sha256,require
from .asr import compare

def assess(expected,report,media_digest,windows):
    require(type(report) is dict and report.get("media_sha256")==media_digest,
            "stale media evidence")
    rows=report.get("segments")
    require(type(rows) is list and len(rows)==len(expected)==len(windows)>0,
            "incomplete segment evidence")
    defects=[]
    for i,(row,text,window) in enumerate(zip(rows,expected,windows)):
        require(type(row) is dict and type(row.get("scene")) is int and row["scene"]==i,
                "invalid segment identity")
        require(row.get("expected_sha256")==sha256(text.encode()),"wrong script evidence")
        observed=row.get("observed")
        require(type(observed) is str and row.get("observed_sha256")==sha256(observed.encode()),
                "wrong transcript evidence")
        start,end=window
        a,b=row.get("speech_start_s"),row.get("speech_end_s")
        if row.get("activity")=="SILENT":
            require(a is None and b is None,"contradictory silence evidence")
            defects.append(i)
            continue
        require(all(type(x) in (int,float) and math.isfinite(x) for x in (start,end,a,b)),
                "missing timing evidence")
        require(0<=start<end and 0<=a<b,"invalid timing")
        verdict=compare(text,observed)["comparison"]
        if verdict!="MATCH" or abs(a-start)>0.25 or b>end+0.25:
            defects.append(i)
    return tuple(defects)

def repair_loop(expected,windows,initial,inspect,replace_segments,*,max_repairs=2):
    """Callbacks are trusted qualification adapters. Recheck entire new media.
    Unknown evidence or unchanged output quarantines; no blind retries."""
    require(type(max_repairs) is int and 0<=max_repairs<=2,"repair bound")
    current=initial; history=[]
    for attempt in range(max_repairs+1):
        try:
            require(type(current) is bytes and bool(current),"missing media")
            identity=sha256(current)
            report=inspect(current)
            defects=assess(expected,report,identity,windows)
            history.append({"media_sha256":identity,"defects":defects})
            if not defects:
                return {"status":"CANDIDATE_MATCH","history":history,"release":"NO-GO"}
            if attempt==max_repairs:break
            updated=replace_segments(current,defects,tuple(expected[i] for i in defects))
            require(type(updated) is bytes and sha256(updated)!=identity,"repair did not change media")
            current=updated
        except (ValueError,TypeError,KeyError,OSError):
            break
    return {"status":"QUARANTINED","history":history,"release":"NO-GO"}
