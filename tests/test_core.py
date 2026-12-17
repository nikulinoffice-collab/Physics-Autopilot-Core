"""PA-CS-001 offline qualification. No live services or publish transports."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import math
from pathlib import Path
import tempfile
import unittest

from physics_autopilot.core.contracts import (
    Record, ContractError, REQUIRED_GATES, canonical, sha256, verify_artifacts,
)
from physics_autopilot.core.fixtures import build_fixture, FIXTURE_REVIEWER_KEYS
from physics_autopilot.release.gate import sign_fixture_report, fixture_policy
from physics_autopilot.core.workflow import Job, Stage, StageEvidence, OFFLINE_PATH
from physics_autopilot.core.store import FixtureQueue
from physics_autopilot.ai.gateway import Route, FixtureQuotaLedger, FixtureGateway
from physics_autopilot.media.compiler import OfflineFixtureRenderer

D = sha256(b"synthetic-digest")

def mutate(record, **changes):
    return Record.make(record.kind, {**record.payload, **changes})

class ContractTests(unittest.TestCase):
    def setUp(self):
        self.f = build_fixture()

    def records(self):
        f = self.f
        g = f["gate_inputs"]
        result = f["gate"].evaluate(**g)
        self.assertTrue(result.fixture_allowed)
        return [f["topic"], f["sources"], f["lesson"], f["scene"], f["rendered"].record,
                f["narration"], g["final_media"], g["reports"][0], result.decision,
                f["receipt"], g["policy"], g["consent"]]

    def test_all_versioned_contracts_roundtrip_and_missing_extra_fields(self):
        records = self.records()
        self.assertEqual(len({r.kind for r in records}), 12)
        for record in records:
            with self.subTest(kind=record.kind):
                self.assertEqual(Record(record.data).digest, record.digest)
                self.assertEqual(Record.make(record.kind, record.payload).data, record.data)
                for key in record.payload:
                    p = record.payload
                    p.pop(key)
                    with self.assertRaises(ContractError):
                        Record.make(record.kind, p)
                with self.assertRaises(ContractError):
                    mutate(record, unknown_field="no")
                with self.assertRaises(ContractError):
                    Record(canonical({"kind": record.kind, "schema_version": 2,
                                      "payload": record.payload}))

    def test_duplicate_keys_noncanonical_and_nonfinite_json(self):
        for raw in (b'{"kind":"a","kind":"b"}', b'{"a":NaN}', b'{"a":Infinity}',
                    b'{"a":1}', self.f["scene"].data + b"\n"):
            with self.subTest(raw=raw), self.assertRaises(ContractError):
                Record(raw)

    def test_scene_schema_rejects_bad_units_code_nan_and_ranges(self):
        scene = self.f["scene"]
        bad = [
            {"family": "arbitrary_python"}, {"code": "import os"},
            {"parameters": {"height": {"value": 20, "unit": "kg"},
                            "gravity": {"value": 10, "unit": "m/s^2"}}},
            {"parameters": {"height": {"value": math.nan, "unit": "m"},
                            "gravity": {"value": 10, "unit": "m/s^2"}}},
            {"parameters": {"height": {"value": -1, "unit": "m"},
                            "gravity": {"value": 10, "unit": "m/s^2"}}},
            {"duration_s": 3, "checkpoints_s": [0, 3]},
            {"checkpoints_s": [0, 2, 1]}, {"checkpoints_s": [0, 1, 1, 2]},
            {"duration_s": True}, {"revision": True}, {"camera": "untrusted"},
        ]
        for change in bad:
            with self.subTest(change=change), self.assertRaises(ContractError):
                mutate(scene, **change)

    def test_records_are_immutable_and_claims_are_bound(self):
        lesson = self.f["lesson"]
        p = lesson.payload
        p["segments"][0]["text"] = "changed"
        self.assertNotEqual(p, lesson.payload)
        with self.assertRaises(ContractError):
            Record.make("ReviewedLesson", p)
        with self.assertRaises(ContractError):
            mutate(self.f["sources"], claims=[{"claim_id": "c", "source_ids": ["absent"],
                                               "assumptions": []}])

    def test_exact_artifact_coverage(self):
        g = self.f["gate_inputs"]
        self.assertTrue(verify_artifacts(g["final_media"], g["blobs"]))
        for key in g["blobs"]:
            with self.subTest(key=key), self.assertRaises(ContractError):
                verify_artifacts(g["final_media"], {**g["blobs"], key: b"replaced"})
        with self.assertRaises(ContractError):
            verify_artifacts(g["final_media"], {})
        with self.assertRaises(ContractError):
            verify_artifacts(g["final_media"], {**g["blobs"], "extra": b"x"})

class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.f = build_fixture()
        self.args = self.f["gate_inputs"]
        self.gate = self.f["gate"]

    def denied(self, **changes):
        result = self.gate.evaluate(**{**self.args, **changes})
        self.assertFalse(result.fixture_allowed)
        self.assertFalse(result.public_authorized)
        self.assertIsNone(result.decision)

    def report_change(self, **changes):
        original = self.args["reports"][0]
        p = {**original.payload, **changes}
        # Sign with original trusted key, even when claimed identity is changed.
        forged = sign_fixture_report(p, FIXTURE_REVIEWER_KEYS[original.payload["checker_id"]])
        return [forged, *self.args["reports"][1:]]

    def test_fixture_decision_only_and_no_public_path(self):
        result = self.gate.evaluate(**self.args)
        self.assertTrue(result.fixture_allowed)
        self.assertFalse(result.public_authorized)
        self.assertEqual(result.decision.payload["scope"], "fixture_only")
        self.assertEqual(result.decision.payload["expires_at"], 180)
        self.assertEqual(len(result.decision.payload["report_digests"]), 14)
        self.assertFalse(self.args["policy"].payload["public_enabled"])
        for scope in ("public", "private", None):
            self.denied(scope=scope)

    def test_missing_duplicate_unexpected_gate(self):
        r = self.args["reports"]
        self.denied(reports=r[:-1])
        self.denied(reports=[r[0], *r[:-1]])
        self.denied(reports=self.report_change(gate_id="G15"))
        self.denied(reports=[None, *r[1:]])
        self.denied(reports=r + [r[0]])

    def test_fail_unknown_blockers_stale_future(self):
        for change in ({"status": "FAIL"}, {"status": "UNKNOWN"},
                       {"blocking_issues": ["defect"]}, {"expires_at": 100},
                       {"issued_at": 101}):
            with self.subTest(change=change):
                self.denied(reports=self.report_change(**change))

    def test_report_identity_binding_and_authentication(self):
        for change in ({"job_id": "other-job"}, {"revision": 2},
                       {"artifact_digest": D}, {"policy_digest": D},
                       {"checker_id": "fixture-producer"},
                       {"checker_id": "fixture-media"}, {"checker_version": "wrong"}):
            with self.subTest(change=change):
                self.denied(reports=self.report_change(**change))
        r = self.args["reports"]
        self.denied(reports=[mutate(r[0], signature=D), *r[1:]])
        self.denied(final_media=mutate(self.args["final_media"], revision=2))
        self.denied(final_media=mutate(self.args["final_media"], producer_id="fixture-science"))

    def test_media_metadata_policy_consent_and_evidence_binding(self):
        for name in ("mp4", "metadata", "thumbnail", "scene/0", "narration", "captions"):
            self.denied(blobs={**self.args["blobs"], name: b"changed"})
        p = self.args["policy"]
        self.denied(policy=mutate(p, revision=2))
        self.denied(policy=mutate(p, public_enabled=True))
        self.denied(now=200)
        c = self.args["consent"]
        self.denied(consent=mutate(c, revoked=True))
        self.denied(consent=mutate(c, scope="public"))
        self.denied(consent=mutate(c, expires_at=100))
        self.denied(evidence={})
        e = dict(self.args["evidence"])
        e[next(iter(e))] = b"changed"
        self.denied(evidence=e)
        self.denied(final_media=mutate(self.args["final_media"],
            codec_profile="H264_AAC_1080P30", synthetic=False))

class WorkflowTests(unittest.TestCase):
    def evidence(self, j, status="PASS", **changes):
        return StageEvidence(**{**{"job_id": j.job_id, "revision": j.revision,
            "from_stage": j.stage, "attempt": j.attempt, "status": status,
            "evidence_digest": D}, **changes})

    def test_illegal_transition_and_unknown_do_not_advance(self):
        j = Job("job", 1, 100)
        for e in (self.evidence(j, "UNKNOWN"), self.evidence(j, "FAIL"),
                  self.evidence(j, from_stage=Stage.RENDERED),
                  self.evidence(j, revision=2), self.evidence(j, job_id="other")):
            with self.assertRaises(ContractError):
                j.advance(e, 1)
        with self.assertRaises(ContractError):
            Job("job", 1, 100, stage=Stage.PUBLISHED_VERIFIED)

    def test_all_offline_transitions_and_public_absence(self):
        j = Job("job", 1, 100)
        for expected in OFFLINE_PATH[1:]:
            j = j.advance(self.evidence(j), 1)
            self.assertEqual(j.stage, expected)
        self.assertFalse(j.can_dispatch(1))
        self.assertEqual(j.stage, Stage.QA_PASSED)

    def test_retry_exhaustion_and_stale_evidence(self):
        j = Job("job", 1, 100)
        old = self.evidence(j)
        for i in range(1, 4):
            self.assertEqual(j.attempt, i)
            j = j.fail(self.evidence(j, "UNKNOWN"), 2)
            self.assertFalse(j.can_dispatch(2))
            if i < 3:
                j = j.resume(3)
                with self.assertRaises(ContractError):
                    j.advance(old, 3)
        self.assertEqual(j.stage, Stage.QUARANTINED)

    def test_cancel_pause_quota_and_deadline(self):
        j = Job("job", 1, 10)
        self.assertFalse(j.pause(1).can_dispatch(1))
        q = j.wait_for_quota(1)
        self.assertEqual(q.resume(2).attempt, 1)
        self.assertEqual(q.resume(10).stage, Stage.QUARANTINED)
        cancelled = q.cancel()
        self.assertFalse(cancelled.can_dispatch(2))
        with self.assertRaises(ContractError):
            cancelled.resume(2)
        with self.assertRaises(ContractError):
            j.advance(self.evidence(j), 10)

class GatewayTests(unittest.TestCase):
    def route(self, model="free-model", **changes):
        return Route(**{**{"provider": "fixture-provider", "account": "fixture-account",
            "model": model, "capability": "text", "valid_until": 100,
            "price_microdollars": 0, "free_verified": True, "commercial_use": True,
            "billing_verified": True, "account_quota": 5}, **changes})

    def test_blocked_routes_never_invoke_transport(self):
        routes = [self.route("paid", price_microdollars=1),
                  self.route("unknown", price_microdollars=None),
                  self.route("expired", valid_until=1),
                  self.route("unverified", free_verified=False),
                  self.route("billing", billing_verified=False),
                  self.route("rights", commercial_use=False)]
        calls = []
        ledger = FixtureQuotaLedger(routes, 100)
        gateway = FixtureGateway(ledger, lambda *args: calls.append(args) or b"response")
        for i, route in enumerate(routes):
            with self.assertRaises(ContractError):
                gateway.call(f"req-{i}", route.key, 2, b"prompt")
        with self.assertRaises(ContractError):
            gateway.call("missing", self.route("absent").key, 2, b"prompt")
        self.assertEqual(calls, [])
        self.assertEqual(ledger.used_units, 0)

    def test_concurrent_shared_account_quota(self):
        routes = [self.route("model-a"), self.route("model-b")]
        ledger = FixtureQuotaLedger(routes, 100)
        gateway = FixtureGateway(ledger, lambda *args: b"response")
        def attempt(i):
            try:
                gateway.call(f"req-{i}", routes[i % 2].key, 2, b"prompt")
                return True
            except ContractError:
                return False
        with ThreadPoolExecutor(max_workers=12) as executor:
            successes = list(executor.map(attempt, range(40)))
        self.assertEqual(sum(successes), 5)
        self.assertEqual(ledger.used_units, 5)
        self.assertTrue(all(x.status == "SUCCESS" for x in ledger.snapshot()))

    def test_unknown_outcome_is_not_refunded_or_replayed(self):
        route = self.route(account_quota=1)
        ledger = FixtureQuotaLedger([route], 1)
        calls = []
        def transport(*args):
            calls.append(args)
            raise TimeoutError("synthetic")
        gateway = FixtureGateway(ledger, transport)
        with self.assertRaises(TimeoutError):
            gateway.call("req", route.key, 2, b"prompt")
        self.assertEqual(ledger.snapshot()[0].status, "UNKNOWN")
        self.assertEqual(ledger.used_units, 1)
        for req in ("req", "next"):
            with self.assertRaises(ContractError):
                gateway.call(req, route.key, 2, b"prompt")
        self.assertEqual(len(calls), 1)

    def test_global_quota_and_invalid_price_type(self):
        route = self.route(account_quota=10)
        ledger = FixtureQuotaLedger([route], 2)
        ledger.reserve("req", route.key, 2, 2)
        with self.assertRaises(ContractError):
            ledger.reserve("req2", route.key, 2)
        with self.assertRaises(ContractError):
            self.route(price_microdollars=False)

class QueueTests(unittest.TestCase):
    def test_persistence_fencing_and_idempotent_replay(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fixture.sqlite"
            q = FixtureQueue(path)
            self.assertTrue(q.enqueue("job", 1, D))
            self.assertFalse(q.enqueue("job", 1, D))
            with self.assertRaises(ContractError):
                q.enqueue("job", 1, sha256(b"other"))
            lease1 = q.claim("job", 1, "worker1", 1, 5)
            self.assertIsNone(q.claim("job", 1, "worker2", 2, 5))
            q = FixtureQueue(path)  # Simulated process restart.
            lease2 = q.claim("job", 1, "worker2", 6, 5)
            self.assertGreater(lease2.token, lease1.token)
            self.assertFalse(q.can_dispatch(lease1, 6))
            with self.assertRaises(ContractError):
                q.complete(lease1, D, 6)
            self.assertEqual(q.complete(lease2, D, 7), "COMPLETED")
            q = FixtureQueue(path)
            self.assertEqual(q.complete(lease2, D, 8), "REPLAY")
            self.assertEqual(q.snapshot("job", 1)["output_digest"], D)
            with self.assertRaises(ContractError):
                q.complete(lease2, sha256(b"different"), 8)
            self.assertIsNone(q.claim("job", 1, "worker3", 12, 5))

    def test_concurrent_claim_and_cancel(self):
        with tempfile.TemporaryDirectory() as folder:
            q = FixtureQueue(Path(folder) / "fixture.sqlite")
            q.enqueue("job", 1, D)
            def claim(i):
                return q.claim("job", 1, f"worker-{i}", 1, 10)
            with ThreadPoolExecutor(max_workers=8) as executor:
                leases = [x for x in executor.map(claim, range(16)) if x]
            self.assertEqual(len(leases), 1)
            q.cancel("job", 1)
            self.assertFalse(q.can_dispatch(leases[0], 2))
            self.assertIsNone(q.claim("job", 1, "next", 20, 10))
            with self.assertRaises(ContractError):
                q.complete(leases[0], D, 2)

class RendererTests(unittest.TestCase):
    def test_deterministic_synthetic_free_fall(self):
        f = build_fixture()
        a = f["rendered"]
        b = OfflineFixtureRenderer().render(f["scene"])
        self.assertEqual(a, b)
        self.assertTrue(a.record.payload["synthetic"])
        self.assertEqual(sha256(a.media), a.record.payload["media_digest"])
        self.assertIn(b"NOT_VIDEO", a.media)
        points = a.record.payload["truth_samples"]
        self.assertEqual([x["values"][0]["value"] for x in points], [20, 15, 0])
        self.assertEqual([x["values"][1]["value"] for x in points], [0, -10, -20])

    def test_renderer_rejects_raw_code_and_unimplemented_family(self):
        with self.assertRaises(ContractError):
            OfflineFixtureRenderer().render({"code": "print('not executed')"})
        scene = build_fixture()["scene"]
        uniform = mutate(scene, family="uniform_motion", parameters={
            "x0": {"value": 0, "unit": "m"}, "velocity": {"value": 1, "unit": "m/s"}})
        with self.assertRaises(ContractError):
            OfflineFixtureRenderer().render(uniform)

if __name__ == "__main__":
    unittest.main()
