"""Actual PostgreSQL, simulated provider transport only."""
import os
import unittest
from concurrent.futures import ThreadPoolExecutor
import psycopg
from physics_autopilot.ai.gateway import Route
from physics_autopilot.ai.durable import PostgresQuotaLedger
from physics_autopilot.ai.qualification_gateway import QualificationGateway
from physics_autopilot.core.contracts import ContractError,sha256,canonical,decode

D=sha256(b"input")
def connect():
    return psycopg.connect(os.environ["PA_TEST_DSN"],connect_timeout=5)
def route(provider,model,account="owner",**changes):
    return Route(**{**dict(provider=provider,account=account,model=model,capability="text",
        valid_until=2**40,price_microdollars=0,free_verified=True,commercial_use=True,
        billing_verified=True,account_quota=4),**changes})
A=route("openrouter","vendor/model:free")
B=route("groq","other/model")
C=route("openrouter","vendor/second:free")

class DurableTests(unittest.TestCase):
    def setUp(self):
        with connect() as db:
            db.execute("DROP TABLE IF EXISTS pa_ai_attempt,pa_ai_budget")
        self.ledger=PostgresQuotaLedger(connect,[A,B,C],6)
        self.ledger.initialize()

    def test_concurrent_restart_shared_quota_and_policy_lock(self):
        def reserve(i):
            return self.ledger.reserve_next(f"op-{i}",D,(A.key,C.key))
        with ThreadPoolExecutor(max_workers=8) as pool:
            result=list(pool.map(reserve,range(16)))
        self.assertEqual(sum(a is not None for a in result),4)
        restarted=PostgresQuotaLedger(connect,[A,B,C],6)
        restarted.initialize()
        self.assertIsNone(restarted.reserve_next("new",D,(C.key,)))
        with self.assertRaises(ContractError):
            restarted.reserve_next(next(a.operation_id for a in result if a),D,(B.key,))
        with self.assertRaises(ContractError):
            PostgresQuotaLedger(connect,[A,B,C],7).initialize()

    def test_rate_limit_fallback_counts_and_no_same_account_model_retry(self):
        calls=[]
        def transport(req):
            p=decode(req.body); calls.append(p["model"])
            if len(calls)==1:return 429,b"rate"
            return 200,canonical({"model":B.model,"choices":[{"finish_reason":"stop",
                "message":{"role":"assistant","content":"fixture"}}],
                "usage":{"prompt_tokens":1,"completion_tokens":1,"total_tokens":2}})
        g=QualificationGateway(self.ledger,transport,{A.key:"fixture-upstream",C.key:"fixture-upstream"})
        self.assertEqual(g.call("op",(A.key,C.key,B.key),"system","prompt"),("SUCCESS","fixture",B.key))
        self.assertEqual(calls,[A.model,B.model])
        self.assertEqual([x[4] for x in self.ledger.history("op")],["RATE_LIMIT","SUCCESS"])
        with self.assertRaises(ContractError): g.call("op",(A.key,C.key,B.key),"system","prompt")
        self.assertEqual(len(calls),2)

    def test_rate_limit_blocks_provider_for_subsequent_operations(self):
        a=self.ledger.reserve_next("first",D,(A.key,))
        self.ledger.settle(a,"RATE_LIMIT")
        self.assertIsNone(self.ledger.reserve_next("second",D,(A.key,C.key)))
        b=self.ledger.reserve_next("second",D,(A.key,B.key))
        self.assertEqual(b.route.key,B.key)

    def test_timeout_unknown_never_falls_back_or_replays(self):
        calls=[]
        def transport(req):
            calls.append(req.endpoint)
            raise TimeoutError("fixture")
        g=QualificationGateway(self.ledger,transport,{A.key:"fixture-upstream"})
        self.assertEqual(g.call("op",(A.key,B.key),"system","prompt"),("UNKNOWN",None,None))
        self.assertEqual(self.ledger.history("op")[0][4],"UNKNOWN")
        restarted=PostgresQuotaLedger(connect,[A,B,C],6);restarted.initialize()
        with self.assertRaises(ContractError):
            QualificationGateway(restarted,transport,{A.key:"fixture-upstream"}).call(
                "op",(A.key,B.key),"system","prompt")
        self.assertEqual(len(calls),1)

    def test_expired_unknown_paid_and_exhausted_global(self):
        with connect() as db: db.execute("DROP TABLE pa_ai_attempt,pa_ai_budget")
        routes=[route("openrouter","vendor/paid:free",price_microdollars=1),
                route("groq","expired",valid_until=1),route("groq","unknown",price_microdollars=None),B]
        ledger=PostgresQuotaLedger(connect,routes,1);ledger.initialize()
        self.assertIsNone(ledger.reserve_next("blocked",D,tuple(x.key for x in routes[:3])))
        a=ledger.reserve_next("allowed",D,(B.key,))
        ledger.settle(a,"UNKNOWN")
        with self.assertRaises(ContractError):ledger.reserve_next("new",D,(B.key,))

if __name__=="__main__":unittest.main()
