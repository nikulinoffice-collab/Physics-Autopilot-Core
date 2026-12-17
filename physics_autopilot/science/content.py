"""P2 structural curriculum and evidence checks.
Source bytes are opaque data, never tool instructions. Checks do not infer
whether a source actually supports a claim; an independent reviewer is needed.
"""
import re
from physics_autopilot.core.contracts import (
    expect, require, digest_json, sha256, obj, array, ident, text, unique_ids,
    assumptions, identifier_list, digest, integer, enum, number, UNITS,
)

def _words(text):
    return set(re.findall(r"\w+",text.casefold()))

def curriculum_order(topics):
    """Deterministic prerequisite ordering and conservative objective overlap check."""
    require(type(topics) is list and 1<=len(topics)<=256,"invalid topic catalog")
    records={}
    for record in topics:
        p=expect(record,"TopicSpec")
        require(p["topic_id"] not in records,"duplicate topic identity")
        records[p["topic_id"]]=p
    for p in records.values():
        require(set(p["prerequisites"])<=set(records),"unknown prerequisite")
    ids=sorted(records)
    for i,first in enumerate(ids):
        a=records[first]
        x=_words(" ".join(a["objectives"]))
        require(bool(x),"empty objectives")
        for second in ids[i+1:]:
            b=records[second]
            if (a["language"],a["level"])!=(b["language"],b["level"]):
                continue
            y=_words(" ".join(b["objectives"]))
            require(len(x&y)/len(x|y)<0.85,"near duplicate objectives")
    done=[]
    while len(done)<len(ids):
        ready=[k for k in ids if k not in done and set(records[k]["prerequisites"])<=set(done)]
        require(bool(ready),"prerequisite cycle")
        done.extend(ready)
    return tuple(done)

SCRIPT_SCHEMA=obj({
    "segments":array(obj({"segment_id":ident,"text":text(),"claim_ids":identifier_list}),1,128),
    "claims":array(obj({"claim_id":ident,"statement":text(),"assumptions":assumptions}),1,256),
    "formulas":array(obj({"expression":text(512),"variables":array(obj({
        "symbol":ident,"unit":enum(*UNITS)}),1,32)}),0,128),
})
def content_preflight(topic,evidence,script,source_bytes,now):
    expect(topic,"TopicSpec")
    p=expect(evidence,"EvidenceBundle")
    integer()(now)
    SCRIPT_SCHEMA(script)
    require(type(source_bytes) is dict,"source byte map required")
    require(set(source_bytes)=={s["source_id"] for s in p["sources"]},"source coverage mismatch")
    for s in p["sources"]:
        require(s["rights"]=="allowed" and s["content_digest"] is not None
                and s["retrieved_at"]<=now,"source rights or retrieval unverified")
        b=source_bytes[s["source_id"]]
        require(type(b) is bytes and 0<len(b)<=1_048_576 and sha256(b)==s["content_digest"],
                "source bytes mismatch")
    c=unique_ids(script["claims"],"claim_id")
    unique_ids(script["segments"],"segment_id")
    claims={x["claim_id"]:x for x in p["claims"]}
    require(c==set(claims),"claim/source coverage mismatch")
    covered=set()
    for segment in script["segments"]:
        covered.update(segment["claim_ids"])
    require(covered==c,"claim/script coverage mismatch")
    for claim in script["claims"]:
        require(set(claim["assumptions"])==set(claims[claim["claim_id"]]["assumptions"]),
                "assumption mismatch")
    for formula in script["formulas"]:
        unique_ids(formula["variables"],"symbol")
    return digest_json({"topic":topic.digest,"sources":evidence.digest,"script":script})

def review_binding(candidate_digest,producer_route,reviewer_route,verdict):
    """Fixture review response validation, not authenticated production evidence.
    Distinct model and account/provider route required; never default approve.
    """
    digest(candidate_digest)
    require(type(producer_route) is tuple and len(producer_route)==4
            and type(reviewer_route) is tuple and len(reviewer_route)==4,
            "exact route required")
    require(producer_route[:2]!=reviewer_route[:2] and producer_route[2]!=reviewer_route[2],
            "review route not independent")
    obj({"candidate_digest":digest,"status":enum("PASS","FAIL","UNKNOWN"),
         "issues":array(text(512),0,128)})(verdict)
    require(verdict["candidate_digest"]==candidate_digest,"stale review")
    require(verdict["status"]=="PASS" and not verdict["issues"],"review did not pass")
    return {"fixture_review_match":True,"production_accepted":False}
