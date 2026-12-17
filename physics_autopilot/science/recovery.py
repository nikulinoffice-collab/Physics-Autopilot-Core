"""Restart deterministic qualification from committed AI responses.
No new scheduler, no production approval, no retry of unresolved external calls.
Trusted scheduler must pin the source/build identity and allocate stable run IDs.
"""
from physics_autopilot.core.contracts import require,digest,digest_json,sha256
from physics_autopilot.ai.qualification_gateway import QualificationGateway
from .lesson_candidate import run_candidate,_input,_route_lists,PRODUCER_SYSTEM,CRITIC_SYSTEM

def resume_candidate(*,build_digest,run_id,topic,evidence,source_bytes,required_laws,
                     producer_routes,reviewer_routes,gateway,now):
    require(type(gateway) is QualificationGateway and gateway.recover,
            "recoverable qualification gateway required")
    digest(build_digest)
    _route_lists(producer_routes,reviewer_routes)
    context=_input(topic,evidence,source_bytes,required_laws,now)
    identity=digest_json({"schema":1,"build":build_digest,"topic":topic.digest,
        "context":context,"producer_routes":producer_routes,"reviewer_routes":reviewer_routes,
        "producer_policy":PRODUCER_SYSTEM,"critic_policy":CRITIC_SYSTEM,
        "budget":gateway.ledger.policy_digest})
    gateway.ledger.register_run(run_id,identity)
    return run_candidate(run_id=run_id,topic=topic,evidence=evidence,source_bytes=source_bytes,
        required_laws=required_laws,producer_routes=producer_routes,
        reviewer_routes=reviewer_routes,gateway=gateway,now=now)
