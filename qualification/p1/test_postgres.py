"""Real PostgreSQL qualification; run only against a disposable test database."""
import os
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
import psycopg
from physics_autopilot.core.postgres import PostgresQueue
from physics_autopilot.core.contracts import ContractError,sha256

D=sha256(b"p1 test")
def connect():
    return psycopg.connect(os.environ["PA_TEST_DSN"],connect_timeout=5)

class PostgreSQLTests(unittest.TestCase):
    def setUp(self):
        self.q=PostgresQueue(connect)
        self.q.initialize()
        with connect() as db:
            db.execute("TRUNCATE pa_outbox,pa_jobs RESTART IDENTITY")

    def test_real_concurrency_fencing_replay_and_outbox(self):
        self.assertTrue(self.q.enqueue("a",1,D))
        self.assertFalse(self.q.enqueue("a",1,D))
        with self.assertRaises(ContractError):
            self.q.enqueue("a",1,sha256(b"other"))
        with ThreadPoolExecutor(max_workers=8) as pool:
            leases=[x for x in pool.map(lambda n:self.q.claim("a",1,f"w{n}",2),range(12)) if x]
        self.assertEqual(len(leases),1)
        old=leases[0]
        time.sleep(2.1)
        q=PostgresQueue(connect)
        new=q.claim("a",1,"new",30)
        self.assertGreater(new.token,old.token)
        self.assertFalse(q.can_dispatch(old))
        with self.assertRaises(ContractError):
            q.complete(old,D)
        self.assertEqual(q.complete(new,D),"COMPLETED")
        self.assertEqual(PostgresQueue(connect).complete(new,D),"REPLAY")
        self.assertEqual(q.events("a",1),[(new.token,D,"STAGE_COMPLETED")])

    def test_atomic_outbox_rollback(self):
        self.q.enqueue("b",1,D)
        lease=self.q.claim("b",1,"w",30)
        with connect() as db:
            db.execute("""ALTER TABLE pa_outbox ADD CONSTRAINT pa_test_reject
                          CHECK (output_digest <> '%s')""" % D)
        try:
            with self.assertRaises(psycopg.Error):
                self.q.complete(lease,D)
            self.assertEqual(self.q.snapshot("b",1)[0],"LEASED")
            self.assertEqual(self.q.events("b",1),[])
        finally:
            with connect() as db:
                db.execute("ALTER TABLE pa_outbox DROP CONSTRAINT pa_test_reject")
        self.assertEqual(self.q.complete(lease,D),"COMPLETED")

    def test_cancel_stale_dispatch(self):
        self.q.enqueue("c",1,D)
        lease=self.q.claim("c",1,"w",30)
        self.q.cancel("c",1)
        self.assertFalse(self.q.can_dispatch(lease))
        self.assertIsNone(self.q.claim("c",1,"new",30))
        with self.assertRaises(ContractError):
            self.q.complete(lease,D)
        self.assertEqual(self.q.events("c",1),[])

if __name__=="__main__":
    unittest.main()
