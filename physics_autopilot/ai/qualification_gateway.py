"""Exercise durable routing and wire contracts with an injected test transport.
No built-in network client. Only the trusted qualification harness can inject
a transport. A timeout or invalid reply is charged and never retried.
"""
from physics_autopilot.core.contracts import require,digest_json,integer
from .durable import PostgresQuotaLedger
from .wire import prepare,interpret

class QualificationGateway:
    def __init__(self,ledger,transport,upstreams,*,recover=False):
        require(type(ledger) is PostgresQuotaLedger and callable(transport),"qualification only")
        require(type(upstreams) is dict,"trusted upstream map required")
        self.ledger=ledger
        self._transport=transport
        self._upstreams=dict(upstreams)
        require(type(recover) is bool,"invalid recovery flag")
        self.recover=recover

    def call(self,operation_id,keys,system,prompt,max_tokens=512):
        integer(1,2048)(max_tokens)
        # Bind the complete input, exact ordered candidates and endpoint policy.
        identity=digest_json({"keys":list(keys),"system":system,"prompt":prompt,
                              "max_tokens":max_tokens,"upstreams":[
                                  [list(k),self._upstreams.get(k)] for k in keys]})
        if self.recover:
            saved=self.ledger.recover_success(operation_id,identity,keys)
            if saved is not None:return saved
        for _ in range(3):
            attempt=self.ledger.reserve_next(operation_id,identity,keys)
            if attempt is None: return ("WAIT_QUOTA",None,None)
            route=attempt.route
            upstream=self._upstreams.get(route.key)
            try:
                request=prepare(route,system,prompt,max_tokens,upstream=upstream)
                status,body=self._transport(request)
                outcome,result=interpret(route,status,body,expected_upstream=upstream)
            except Exception:
                self.ledger.settle(attempt,"UNKNOWN")
                return ("UNKNOWN",None,None)
            self.ledger.settle(attempt,outcome,response=result if outcome=="SUCCESS" else None)
            if outcome=="SUCCESS": return (outcome,result,route.key)
            if outcome!="RATE_LIMIT": return ("UNKNOWN",None,None)
        return ("WAIT_QUOTA",None,None)
