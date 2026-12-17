"""Vetted-catalog research selection (R26). No arbitrary web fetch or LLM tools.
An externally maintained rights/evidence register is required. This module
selects exact claim coverage from a trusted catalog, never infers source truth.
"""
from physics_autopilot.core.contracts import (
    Record,expect,obj,array,ident,digest,integer,enum,text,url,require,sha256,unique_ids,
)

ENTRY=obj({"source_id":ident,"url":url,"retrieved_at":integer(),
    "expires_at":integer(),"rights":enum("allowed","unknown","restricted"),
    "content_digest":digest,"topic_ids":array(ident,1,64,True),
    "claim_ids":array(ident,1,256,True),"rights_evidence_digest":digest})
CLAIM=obj({"claim_id":ident,"assumptions":array(text(512),0,64,True)})

def select_evidence(*,topic,job_id,revision,claims,catalog,blobs,now):
    t=expect(topic,"TopicSpec")
    ident(job_id);integer(1,1_000_000)(revision);integer()(now)
    array(CLAIM,1,32)(claims)
    required=unique_ids(claims,"claim_id")
    array(ENTRY,1,128)(catalog)
    unique_ids(catalog,"source_id")
    require(type(blobs) is dict,"trusted blob map required")
    admitted=[]
    for s in catalog:
        if (t["topic_id"] not in s["topic_ids"] or s["rights"]!="allowed"
            or not s["retrieved_at"]<=now<s["expires_at"]
            or not required.intersection(s["claim_ids"])):
            continue
        data=blobs.get(s["content_digest"])
        rights=blobs.get(s["rights_evidence_digest"])
        if (type(data) is not bytes or not 0<len(data)<=32768
            or sha256(data)!=s["content_digest"]
            or type(rights) is not bytes or not 0<len(rights)<=32768
            or sha256(rights)!=s["rights_evidence_digest"]):
            continue
        data.decode("utf-8",errors="strict")
        admitted.append(s)
    # Choose deterministic bounded set cover; no model-provided URLs.
    chosen=[];uncovered=set(required)
    while uncovered:
        options=[s for s in admitted if uncovered.intersection(s["claim_ids"])]
        require(bool(options),"required claim has no eligible source")
        pick=min(options,key=lambda s:(-len(uncovered.intersection(s["claim_ids"])),s["source_id"]))
        chosen.append(pick)
        uncovered.difference_update(pick["claim_ids"])
    require(sum(len(blobs[s["content_digest"]]) for s in chosen)<=32000,
            "source bundle exceeds research budget")
    sources=[{k:s[k] for k in ("source_id","url","retrieved_at","rights","content_digest")}
             for s in chosen]
    bound=[{**c,"source_ids":[s["source_id"] for s in chosen if c["claim_id"] in s["claim_ids"]]}
           for c in claims]
    bundle=Record.make("EvidenceBundle",{"job_id":job_id,"revision":revision,
        "sources":sources,"claims":bound})
    return bundle,{s["source_id"]:blobs[s["content_digest"]] for s in chosen}
