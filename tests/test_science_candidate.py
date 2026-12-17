import copy
import math
import unittest
from physics_autopilot.core.contracts import Record,ContractError,sha256
from physics_autopilot.core.fixtures import build_fixture
from physics_autopilot.science.mechanics import samples,verify_samples
from physics_autopilot.science.content import curriculum_order,content_preflight,review_binding

def scene(family,parameters,duration=2):
    return Record.make("SceneSpec",{"job_id":"test","revision":1,"scene_id":"s",
        "family":family,"parameters":{k:{"value":v,"unit":u} for k,(v,u) in parameters.items()},
        "claim_ids":["c"],"camera":"fixed_2d","layout":"diagram","duration_s":duration,
        "checkpoints_s":[0,duration]})

def topic(i,objectives,prereqs=()):
    return Record.make("TopicSpec",{"topic_id":i,"objectives":[objectives],
        "level":"school","language":"en","prerequisites":list(prereqs),
        "novelty_rationale":"fixture"})

class MechanicsTests(unittest.TestCase):
    def test_initial_families_independent_reference_values(self):
        cases=[
            (scene("uniform_motion",{"x0":(3,"m"),"velocity":(-4,"m/s")}),
             {"position_m":-5,"velocity_m_s":-4}),
            (scene("constant_acceleration",{"x0":(1,"m"),"velocity":(4,"m/s"),
                                           "acceleration":(-3,"m/s^2")}),
             {"position_m":3,"velocity_m_s":-2}),
            (scene("free_fall",{"height":(20,"m"),"gravity":(10,"m/s^2")}),
             {"height_m":0,"velocity_m_s":-20}),
            (scene("newton2",{"mass":(2,"kg"),"net_force":(-6,"N")}),
             {"acceleration_m_s2":-3}),
            (scene("work_energy",{"force":(-5,"N"),"displacement":(3,"m")}),
             {"work_j":-15}),
        ]
        for s,end in cases:
            with self.subTest(family=s.payload["family"]):
                data=samples(s)
                self.assertEqual(data[-1]["values"],end)
                self.assertTrue(verify_samples(s,data))
                bad=copy.deepcopy(data); k=next(iter(end))
                bad[-1]["values"][k]+=1
                with self.assertRaises(ContractError): verify_samples(s,bad)

    def test_boundary_and_nonfinite_rejection(self):
        s=scene("newton2",{"mass":(0.001,"kg"),"net_force":(1e6,"N")})
        self.assertEqual(samples(s)[0]["values"]["acceleration_m_s2"],1e9)
        s=scene("work_energy",{"force":(1e6,"N"),"displacement":(1e4,"m")})
        self.assertEqual(samples(s)[0]["values"]["work_j"],1e10)
        data=samples(s)
        for value in (True,math.nan,math.inf):
            bad=copy.deepcopy(data); bad[0]["values"]["work_j"]=value
            with self.assertRaises(ContractError): verify_samples(s,bad)
        with self.assertRaises(ContractError): verify_samples(s,data[:-1])
        with self.assertRaises(ContractError):
            scene("free_fall",{"height":(20,"m"),"gravity":(10,"m/s^2")},3)

class ContentTests(unittest.TestCase):
    def test_order_and_cycles_duplicates(self):
        a=topic("a","Define distance and speed")
        b=topic("b","Explain force and momentum",["a"])
        self.assertEqual(curriculum_order([b,a]),("a","b"))
        for catalog in ([a,a],[a,topic("x","Speed and distance define")],
                        [topic("x","Force",["y"]),topic("y","Velocity",["x"])],
                        [topic("x","Force",["missing"])]):
            with self.assertRaises(ContractError): curriculum_order(catalog)

    def test_source_hash_rights_claims_and_repair_binding(self):
        f=build_fixture()
        p=f["lesson"].payload
        script={k:p[k] for k in ("segments","claims","formulas")}
        script["claims"][0]["assumptions"]=f["sources"].payload["claims"][0]["assumptions"]
        sources={"fixture-source":b"SYNTHETIC SOURCE"}
        old=content_preflight(f["topic"],f["sources"],script,sources,100)
        changed=copy.deepcopy(script); changed["segments"][0]["text"]+=" Changed."
        new=content_preflight(f["topic"],f["sources"],changed,sources,100)
        self.assertNotEqual(old,new)
        with self.assertRaises(ContractError):
            content_preflight(f["topic"],f["sources"],script,{"fixture-source":b"tamper"},100)
        p=f["sources"].payload; p["sources"][0]["rights"]="unknown"
        with self.assertRaises(ContractError):
            content_preflight(f["topic"],Record.make("EvidenceBundle",p),script,sources,100)
        changed=copy.deepcopy(script); changed["claims"][0]["assumptions"]=[]
        with self.assertRaises(ContractError):
            content_preflight(f["topic"],f["sources"],changed,sources,100)
        a=("provider-a","account-a","model-a","text")
        b=("provider-b","account-b","model-b","text")
        verdict={"candidate_digest":old,"status":"PASS","issues":[]}
        self.assertFalse(review_binding(old,a,b,verdict)["production_accepted"])
        for d,reviewer,v in ((new,b,verdict),(old,a,verdict),
             (old,b,{**verdict,"status":"UNKNOWN"}),(old,b,{**verdict,"issues":["wrong sign"]})):
            with self.assertRaises(ContractError): review_binding(d,a,reviewer,v)
