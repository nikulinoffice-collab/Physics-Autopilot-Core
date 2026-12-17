"""P2 PostgreSQL candidate quota ledger. No live credentials or transport.
One immutable qualification budget per database; no automatic reset or refund.
Every attempted dispatch (including UNKNOWN and 429) consumes capacity.
"""
from dataclasses import asdict, dataclass
from physics_autopilot.core.contracts import (
    canonical, digest_json, require, ident, integer, digest, sha256, text,
)
from .gateway import Route, _route_key

DDL=(
    """CREATE TABLE IF NOT EXISTS pa_ai_budget (
      id integer PRIMARY KEY CHECK(id=1), policy_digest text NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS pa_ai_attempt (
      operation_id text NOT NULL, attempt integer NOT NULL CHECK(attempt BETWEEN 1 AND 3),
      payload_digest text NOT NULL, provider text NOT NULL, account text NOT NULL,
      model text NOT NULL, capability text NOT NULL, units integer NOT NULL CHECK(units>0),
      state text NOT NULL CHECK(state IN ('RESERVED','SUCCESS','RATE_LIMIT','UNKNOWN','FAILURE')),
      PRIMARY KEY(operation_id,attempt), UNIQUE(operation_id,provider,account,model,capability))""",
    "ALTER TABLE pa_ai_attempt ADD COLUMN IF NOT EXISTS response_text text",
    "ALTER TABLE pa_ai_attempt ADD COLUMN IF NOT EXISTS response_digest text",
    """CREATE TABLE IF NOT EXISTS pa_lesson_run (
        run_id text PRIMARY KEY, input_digest text NOT NULL)""",
)

@dataclass(frozen=True,slots=True)
class Attempt:
    operation_id:str
    attempt:int
    route:Route
    payload_digest:str
    units:int

class PostgresQuotaLedger:
    """Trusted control plane owns configuration and DB writes.
    Account quota is shared between models. The fixed budget has no time reset;
    rolling windows, authenticated owner approval and live billing remain HOLD.
    """
    def __init__(self,connect,routes,total_quota):
        require(callable(connect),"connection factory required")
        integer(0,1_000_000)(total_quota)
        self._connect=connect
        self._routes={}
        self._groups={}
        self._total=total_quota
        for route in routes:
            require(type(route) is Route and route.key not in self._routes,
                    "invalid or duplicate route")
            require(self._groups.setdefault(route.group,route.account_quota)==route.account_quota,
                    "conflicting account quota")
            self._routes[route.key]=route
        require(0<len(self._routes)<=64,"invalid route count")
        self.policy_digest=digest_json({"total":total_quota,"routes":[
            asdict(self._routes[k]) for k in sorted(self._routes)]})

    def initialize(self):
        with self._connect() as db:
            for sql in DDL: db.execute(sql)
            db.execute("INSERT INTO pa_ai_budget VALUES(1,%s) ON CONFLICT DO NOTHING",
                       (self.policy_digest,))
            self._lock(db)

    def _lock(self,db):
        row=db.execute("SELECT policy_digest FROM pa_ai_budget WHERE id=1 FOR UPDATE").fetchone()
        require(row==(self.policy_digest,),"budget policy mismatch")

    @staticmethod
    def _now(db):
        return db.execute("SELECT floor(extract(epoch from clock_timestamp()))::bigint").fetchone()[0]

    def reserve_next(self,operation_id,payload_digest,ordered_keys,units=1):
        ident(operation_id); digest(payload_digest); integer(1,1_000_000)(units)
        require(type(ordered_keys) is tuple and 1<=len(ordered_keys)<=64,"ordered route tuple required")
        for key in ordered_keys: _route_key(key)
        require(len(set(ordered_keys))==len(ordered_keys),"duplicate candidate route")
        with self._connect() as db:
            self._lock(db)
            history=db.execute("""SELECT attempt,payload_digest,provider,account,model,capability,units,state
                FROM pa_ai_attempt WHERE operation_id=%s ORDER BY attempt""",(operation_id,)).fetchall()
            require(all(h[1]==payload_digest and h[6]==units for h in history),"operation replay mismatch")
            require(all(h[7]=="RATE_LIMIT" for h in history),"operation already dispatched or uncertain")
            require(len(history)<3,"attempt budget exhausted")
            tried={h[2:6] for h in history}
            total=db.execute("SELECT COALESCE(sum(units),0) FROM pa_ai_attempt").fetchone()[0]
            require(total+units<=self._total,"global quota exhausted")
            now=self._now(db)
            for key in ordered_keys:
                route=self._routes.get(key)
                if route is None or key in tried or not route.eligible(now): continue
                # A rate-limited account is not retried via a different model
                # within this operation. No account sharding or quota evasion.
                if any(h[2:4]==route.group for h in history): continue
                # A verified 429 blocks that provider/account for the rest
                # of this fixed qualification budget. Never cycle models/accounts
                # to evade a provider limit. A future live policy may introduce
                # verified Retry-After windows and explicit renewal.
                rate_limited=db.execute("""SELECT 1 FROM pa_ai_attempt
                    WHERE provider=%s AND state='RATE_LIMIT' LIMIT 1""",(route.provider,)).fetchone()
                if rate_limited is not None: continue
                used=db.execute("""SELECT COALESCE(sum(units),0) FROM pa_ai_attempt
                     WHERE provider=%s AND account=%s""",route.group).fetchone()[0]
                if used+units>self._groups[route.group]: continue
                n=len(history)+1
                db.execute("""INSERT INTO pa_ai_attempt
                   (operation_id,attempt,payload_digest,provider,account,model,capability,units,state)
                   VALUES(%s,%s,%s,%s,%s,%s,%s,%s,'RESERVED')""",
                   (operation_id,n,payload_digest,*key,units))
                return Attempt(operation_id,n,route,payload_digest,units)
            return None

    def settle(self,attempt,outcome,*,response=None):
        require(type(attempt) is Attempt and outcome in ("SUCCESS","RATE_LIMIT","UNKNOWN","FAILURE"),
                "invalid attempt settlement")
        response_digest=None
        if response is not None:
            require(outcome=="SUCCESS","only success can store response")
            text(65536)(response)
            response_digest=sha256(response.encode("utf-8",errors="strict"))
        with self._connect() as db:
            self._lock(db)
            row=db.execute("""UPDATE pa_ai_attempt SET state=%s,response_text=%s,response_digest=%s
               WHERE operation_id=%s AND attempt=%s AND payload_digest=%s AND provider=%s
               AND account=%s AND model=%s AND capability=%s AND units=%s
               AND state='RESERVED' RETURNING state""",
               (outcome,response,response_digest,attempt.operation_id,attempt.attempt,attempt.payload_digest,
                *attempt.route.key,attempt.units)).fetchone()
            require(row==(outcome,),"stale or conflicting settlement")
    def register_run(self,run_id,input_digest):
        ident(run_id); digest(input_digest)
        with self._connect() as db:
            self._lock(db)
            db.execute("INSERT INTO pa_lesson_run VALUES(%s,%s) ON CONFLICT DO NOTHING",
                       (run_id,input_digest))
            row=db.execute("SELECT input_digest FROM pa_lesson_run WHERE run_id=%s",
                           (run_id,)).fetchone()
            require(row==(input_digest,),"lesson run identity changed")

    def recover_success(self,operation_id,payload_digest,ordered_keys,units=1):
        """Read only: replay committed response, never redispatch unknown.
        Legacy successes without response bytes are intentionally unrecoverable.
        """
        ident(operation_id); digest(payload_digest); integer(1,1_000_000)(units)
        require(type(ordered_keys) is tuple and 1<=len(ordered_keys)<=64,
                "ordered route tuple required")
        for key in ordered_keys: _route_key(key)
        with self._connect() as db:
            self._lock(db)
            rows=db.execute("""SELECT payload_digest,provider,account,model,capability,
                units,state,response_text,response_digest FROM pa_ai_attempt
                WHERE operation_id=%s ORDER BY attempt""",(operation_id,)).fetchall()
            require(all(row[0]==payload_digest and row[5]==units for row in rows),
                    "operation identity changed")
            if not rows or all(row[6]=="RATE_LIMIT" for row in rows):
                return None
            row=rows[-1]
            require(all(x[6]=="RATE_LIMIT" for x in rows[:-1]) and row[6]=="SUCCESS",
                    "uncertain or incomplete call; no redispatch")
            require(row[1:5] in ordered_keys and row[1:5] in self._routes,
                    "recovered route not admitted")
            require(self._routes[row[1:5]].eligible(self._now(db)),
                    "recovered route eligibility expired")
            text(65536)(row[7])
            require(sha256(row[7].encode("utf-8",errors="strict"))==row[8],
                    "recovered response digest mismatch")
            return ("SUCCESS",row[7],row[1:5])

    def history(self,operation_id):
        ident(operation_id)
        with self._connect() as db:
            self._lock(db)
            return db.execute("""SELECT attempt,provider,account,model,state,units FROM pa_ai_attempt
                WHERE operation_id=%s ORDER BY attempt""",(operation_id,)).fetchall()
