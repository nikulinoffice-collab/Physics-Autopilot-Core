"""P1 PostgreSQL queue: database clock, row locks, fencing and transactional outbox.
The injected connection factory must provide psycopg connections with tuple rows.
No external side effects are performed by an outbox event.
"""
from __future__ import annotations

from .contracts import require, ident, integer, digest
from .store import Lease

DDL = (
    """CREATE TABLE IF NOT EXISTS pa_jobs (
        job_id text NOT NULL, revision integer NOT NULL,
        input_digest text NOT NULL, state text NOT NULL DEFAULT 'QUEUED'
            CHECK(state IN ('QUEUED','LEASED','COMPLETED','CANCELLED')),
        token bigint NOT NULL DEFAULT 0, worker text, issued_at bigint,
        expires_at bigint, output_digest text, PRIMARY KEY(job_id,revision))""",
    """CREATE TABLE IF NOT EXISTS pa_outbox (
        event_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        job_id text NOT NULL, revision integer NOT NULL, token bigint NOT NULL,
        output_digest text NOT NULL, event_type text NOT NULL
            CHECK(event_type = 'STAGE_COMPLETED'),
        FOREIGN KEY(job_id,revision) REFERENCES pa_jobs(job_id,revision),
        UNIQUE(job_id,revision,event_type))""",
)
COLS = "state,token,worker,issued_at,expires_at,output_digest,input_digest"

class PostgresQueue:
    def __init__(self, connect):
        require(callable(connect), "connection factory required")
        self.connect = connect

    def initialize(self):
        with self.connect() as db:
            for sql in DDL:
                db.execute(sql)

    @staticmethod
    def _identity(job_id, revision):
        ident(job_id)
        integer(1,1_000_000)(revision)

    @staticmethod
    def _now(db):
        return db.execute("SELECT floor(extract(epoch from clock_timestamp()))::bigint").fetchone()[0]

    @staticmethod
    def _row(db, job_id, revision, lock=True):
        sql = "SELECT " + COLS + " FROM pa_jobs WHERE job_id=%s AND revision=%s"
        return db.execute(sql + (" FOR UPDATE" if lock else ""), (job_id,revision)).fetchone()

    @staticmethod
    def _same(row, lease):
        return row is not None and row[1:5] == (
            lease.token,lease.worker,lease.issued_at,lease.expires_at)

    def enqueue(self, job_id, revision, input_digest):
        self._identity(job_id,revision)
        digest(input_digest)
        with self.connect() as db:
            inserted = db.execute("""INSERT INTO pa_jobs(job_id,revision,input_digest)
              VALUES(%s,%s,%s) ON CONFLICT DO NOTHING RETURNING job_id""",
              (job_id,revision,input_digest)).fetchone()
            row = self._row(db,job_id,revision)
            require(row is not None and row[6] == input_digest,"conflicting replay")
            return inserted is not None

    def claim(self, job_id, revision, worker, ttl):
        self._identity(job_id,revision)
        ident(worker)
        integer(1,3600)(ttl)
        with self.connect() as db:
            row = self._row(db,job_id,revision)
            now = self._now(db)
            if row is None or not (row[0]=="QUEUED" or
                                  (row[0]=="LEASED" and row[4]<=now)):
                return None
            lease = Lease(job_id,revision,worker,row[1]+1,now,now+ttl)
            db.execute("""UPDATE pa_jobs SET state='LEASED',token=%s,worker=%s,
              issued_at=%s,expires_at=%s WHERE job_id=%s AND revision=%s""",
              (lease.token,worker,now,now+ttl,job_id,revision))
            return lease

    def can_dispatch(self, lease):
        require(type(lease) is Lease,"lease required")
        with self.connect() as db:
            row = self._row(db,lease.job_id,lease.revision)
            now = self._now(db)
            return self._same(row,lease) and row[0]=="LEASED" and lease.issued_at<=now<lease.expires_at

    def complete(self, lease, output_digest):
        require(type(lease) is Lease,"lease required")
        digest(output_digest)
        with self.connect() as db:
            row = self._row(db,lease.job_id,lease.revision)
            now = self._now(db)
            if row and row[0]=="COMPLETED":
                require(self._same(row,lease) and row[5]==output_digest,"conflicting completion replay")
                event = db.execute("""SELECT token,output_digest FROM pa_outbox
                    WHERE job_id=%s AND revision=%s AND event_type='STAGE_COMPLETED'""",
                    (lease.job_id,lease.revision)).fetchone()
                require(event==(lease.token,output_digest),"missing or mismatched outbox event")
                return "REPLAY"
            require(self._same(row,lease) and row[0]=="LEASED"
                    and lease.issued_at<=now<lease.expires_at,"stale or cancelled lease")
            db.execute("""UPDATE pa_jobs SET state='COMPLETED',output_digest=%s
                WHERE job_id=%s AND revision=%s""",(output_digest,lease.job_id,lease.revision))
            db.execute("""INSERT INTO pa_outbox(job_id,revision,token,output_digest,event_type)
                VALUES(%s,%s,%s,%s,'STAGE_COMPLETED')""",
                (lease.job_id,lease.revision,lease.token,output_digest))
            return "COMPLETED"

    def cancel(self,job_id,revision):
        self._identity(job_id,revision)
        with self.connect() as db:
            row=self._row(db,job_id,revision)
            require(row is not None and row[0] in ("QUEUED","LEASED","CANCELLED"),"not cancellable")
            db.execute("UPDATE pa_jobs SET state='CANCELLED' WHERE job_id=%s AND revision=%s",
                       (job_id,revision))

    def snapshot(self,job_id,revision):
        self._identity(job_id,revision)
        with self.connect() as db:
            return self._row(db,job_id,revision,False)

    def events(self,job_id,revision):
        self._identity(job_id,revision)
        with self.connect() as db:
            return db.execute("""SELECT token,output_digest,event_type FROM pa_outbox
              WHERE job_id=%s AND revision=%s ORDER BY event_id""",(job_id,revision)).fetchall()
