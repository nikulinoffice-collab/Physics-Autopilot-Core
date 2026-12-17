"""One integrated P2 qualification path: actual PG ledger + actual CAS,
scripted model transport. No external AI or publication."""
import os
import unittest
import psycopg
from physics_autopilot.ai.gateway import Route
from physics_autopilot.ai.durable import PostgresQuotaLedger
from physics_autopilot.ai.qualification_gateway import QualificationGateway
from physics_autopilot.core.contracts import canonical,decode
from physics_autopilot.science.lesson_candidate import run_candidate,PRODUCER_SYSTEM,CRITIC_SYSTEM
from test_lesson_candidate import fixture,P,R,LAW
from physics_autopilot.science.recovery import resume_candidate
from physics_autopilot.core.contracts import ContractError,sha256
from unittest.mock import patch

def connect():
    return psycopg.connect(os.environ["PA_TEST_DSN"],connect_timeout=5)

class IntegratedLessonTests(unittest.TestCase):
    def setUp(self):
        with connect() as db:db.execute("DROP TABLE IF EXISTS pa_lesson_run,pa_ai_attempt,pa_ai_budget")
        self.routes=[Route(*k,valid_until=2**40,price_microdollars=0,
            free_verified=True,commercial_use=True,billing_verified=True,account_quota=4)
            for k in (P,R)]
        self.ledger=PostgresQuotaLedger(connect,self.routes,8);self.ledger.initialize()
        self.calls=[]
        self.t,self.e,self.sources,self.script=fixture()

    def transport(self,req):
        body=decode(req.body)
        system=body["messages"][0]["content"]
        prompt=decode(body["messages"][1]["content"].encode("ascii"))
        self.calls.append(system)
        if system==PRODUCER_SYSTEM:
            script=fixture()[3]
            if len(self.calls)==1: script["formulas"][0]["expression"]="y=h+g*t**2/2"
            value=script
        elif system==CRITIC_SYSTEM:
            value={"candidate_digest":prompt["candidate_digest"],"status":"PASS","issues":[],
                   "claim_checks":[{"claim_id":"c","status":"PASS"}],
                   "objective_checks":[{"objective_index":0,"status":"PASS"}]}
        else:
            raise AssertionError("unexpected route")
        return 200,canonical({"model":body["model"],"provider":"fixture-upstream",
            "choices":[{"finish_reason":"stop","message":{"role":"assistant",
                        "content":canonical(value).decode("ascii")}}],
            "usage":{"prompt_tokens":10,"completion_tokens":10,"total_tokens":20,"cost":0}})

    def invoke(self,ledger):
        g=QualificationGateway(ledger,self.transport,{P:"fixture-upstream"})
        return run_candidate(run_id="integrated-run",topic=self.t,evidence=self.e,
            source_bytes=self.sources,required_laws=(LAW,),producer_routes=(P,),
            reviewer_routes=(R,),gateway=g,now=100)

    def test_bad_formula_repair_and_durable_replay_denial(self):
        result=self.invoke(self.ledger)
        self.assertEqual(result.status,"CANDIDATE_REVIEWED")
        self.assertEqual(result.attempts,2)
        self.assertFalse(result.production_accepted)
        self.assertEqual(self.calls,[PRODUCER_SYSTEM,PRODUCER_SYSTEM,CRITIC_SYSTEM])
        with connect() as db:
            rows=db.execute("SELECT provider,state,units FROM pa_ai_attempt ORDER BY provider").fetchall()
        self.assertEqual(len(rows),3)
        self.assertTrue(all(x[1:] == ("SUCCESS",1) for x in rows))
        restarted=PostgresQuotaLedger(connect,self.routes,8);restarted.initialize()
        self.assertEqual(self.invoke(restarted).status,"HOLD")
        self.assertEqual(len(self.calls),3)

    def resume(self,ledger,build=None):
        g=QualificationGateway(ledger,self.transport,{P:"fixture-upstream"},recover=True)
        return resume_candidate(build_digest=build or sha256(b"fixture-build"),
            run_id="recoverable-run",topic=self.t,evidence=self.e,source_bytes=self.sources,
            required_laws=(LAW,),producer_routes=(P,),reviewer_routes=(R,),gateway=g,now=100)

    def test_interruption_after_committed_response_resumes_without_repeating(self):
        class Interrupted(BaseException):pass
        # Simulate crash between durable producer response and formula check.
        with patch("physics_autopilot.science.lesson_candidate.verify_formula",side_effect=Interrupted):
            with self.assertRaises(Interrupted):self.resume(self.ledger)
        self.assertEqual(len(self.calls),1)
        restarted=PostgresQuotaLedger(connect,self.routes,8);restarted.initialize()
        result=self.resume(restarted)
        self.assertEqual(result.status,"CANDIDATE_REVIEWED")
        self.assertEqual(result.attempts,2)
        self.assertEqual(len(self.calls),3)
        again=self.resume(restarted)
        self.assertEqual(again.evidence,result.evidence)
        self.assertEqual(len(self.calls),3)
        with self.assertRaises(ContractError):self.resume(restarted,sha256(b"changed-build"))
        self.assertEqual(len(self.calls),3)

    def test_corrupted_checkpoint_holds_and_no_new_calls(self):
        result=self.resume(self.ledger)
        self.assertEqual(result.status,"CANDIDATE_REVIEWED")
        with connect() as db:db.execute("UPDATE pa_ai_attempt SET response_text='corrupt'")
        self.assertEqual(self.resume(self.ledger).status,"HOLD")
        self.assertEqual(len(self.calls),3)

    def test_interrupted_before_settlement_holds_on_restart(self):
        class Interrupted(BaseException):pass
        g=QualificationGateway(self.ledger,lambda req: (_ for _ in ()).throw(Interrupted()),
                               {P:"fixture-upstream"},recover=True)
        with self.assertRaises(Interrupted):
            g.call("interrupted",(P,),"system","prompt")
        restarted=PostgresQuotaLedger(connect,self.routes,8);restarted.initialize()
        calls=[]
        g=QualificationGateway(restarted,lambda req:calls.append(req),
                               {P:"fixture-upstream"},recover=True)
        with self.assertRaises(ContractError):g.call("interrupted",(P,),"system","prompt")
        self.assertEqual(calls,[])

if __name__=="__main__":unittest.main()
