import unittest
from physics_autopilot.core.contracts import Record,ContractError,sha256,decode
from physics_autopilot.core.fixtures import build_fixture
from physics_autopilot.science.research import select_evidence
from physics_autopilot.media.storyboard import compile_storyboard,validate_storyboard

class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.f=build_fixture()
        self.t=self.f["topic"]
        self.claims=[{"claim_id":"c","assumptions":["constant gravity"]}]
        data=b"Synthetic source only."
        rights=b"Synthetic rights evidence only."
        self.blobs={sha256(data):data,sha256(rights):rights}
        self.entry={"source_id":"src","url":"https://example.invalid/research",
            "retrieved_at":1,"expires_at":200,"rights":"allowed","content_digest":sha256(data),
            "topic_ids":[self.t.payload["topic_id"]],"claim_ids":["c"],
            "rights_evidence_digest":sha256(rights)}

    def invoke(self,catalog,**kwargs):
        return select_evidence(**{**dict(topic=self.t,job_id="j",revision=1,
            claims=self.claims,catalog=catalog,blobs=self.blobs,now=100),**kwargs})

    def test_selects_exact_eligible_coverage(self):
        bad={**self.entry,"source_id":"bad","rights":"unknown"}
        record,blobs=self.invoke([bad,self.entry])
        self.assertEqual(record.payload["claims"][0]["source_ids"],["src"])
        self.assertEqual(blobs,{"src":self.blobs[self.entry["content_digest"]]})

    def test_unknown_expired_corrupt_missing_and_unrelated_block(self):
        for entry in ({**self.entry,"rights":"restricted"},
                      {**self.entry,"expires_at":100},
                      {**self.entry,"topic_ids":["other"]},
                      {**self.entry,"claim_ids":["other"]}):
            with self.assertRaises(ContractError):self.invoke([entry])
        for key in self.blobs:
            with self.assertRaises(ContractError):
                self.invoke([self.entry],blobs={**self.blobs,key:b"tampered"})

class StoryboardTests(unittest.TestCase):
    def test_exact_scene_identity_and_physical_samples(self):
        f=build_fixture()
        data=compile_storyboard(f["lesson"],[f["scene"]],[5])
        p=decode(data)
        self.assertTrue(p["qualification_only"])
        self.assertEqual(p["duration_s"],5)
        self.assertEqual(p["scenes"][0]["physical_samples"][-1]["values"]["height_m"],0)
        self.assertEqual(validate_storyboard(data,f["lesson"],[f["scene"]],[5]),sha256(data))
        with self.assertRaises(ContractError):
            validate_storyboard(data,f["lesson"],[f["scene"]],[6])

    def test_bad_mapping_and_duration_fail(self):
        f=build_fixture()
        for change in ({"revision":2},{"claim_ids":["unrelated"]},{"job_id":"wrong"}):
            s=Record.make("SceneSpec",{**f["scene"].payload,**change})
            with self.assertRaises(ContractError):
                compile_storyboard(f["lesson"],[s],[5])
        with self.assertRaises(ContractError):
            compile_storyboard(f["lesson"],[f["scene"]],[1])
        with self.assertRaises(ContractError):
            compile_storyboard(f["lesson"],[],[])
