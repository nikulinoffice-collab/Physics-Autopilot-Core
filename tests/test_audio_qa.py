import unittest
from physics_autopilot.media.audio_qa import repair_loop
from physics_autopilot.media.asr import compare
from physics_autopilot.core.contracts import sha256
class AudioRepairTests(unittest.TestCase):
    def setUp(self):
        self.text=("minus twenty meters","ten seconds")
        self.windows=((0,2),(2,4))
    def report(self,media):
        observed=self.text if media==b"fixed" else ("twenty meters","ten seconds")
        return {"media_sha256":sha256(media),"segments":[
            {"scene":i,"observed":o,"speech_start_s":i*2,"speech_end_s":i*2+1,
             **compare(t,o)} for i,(t,o) in enumerate(zip(self.text,observed))]}
    def test_targeted_repair_and_full_recheck(self):
        calls=[]
        def replace(media,ids,text):
            calls.append((ids,text));return b"fixed"
        result=repair_loop(self.text,self.windows,b"bad",self.report,replace)
        self.assertEqual(calls,[((0,),("minus twenty meters",))])
        self.assertEqual(result["status"],"CANDIDATE_MATCH")
        self.assertEqual(len(result["history"]),2)
        self.assertEqual(result["release"],"NO-GO")
    def test_stale_and_missing_timing(self):
        for kind in ("stale","missing"):
            def inspect(media):
                r=self.report(media)
                if kind=="stale":r["media_sha256"]=sha256(b"old")
                else:del r["segments"][0]["speech_end_s"]
                return r
            result=repair_loop(self.text,self.windows,b"bad",inspect,lambda *_:self.fail("unsafe repair"))
            self.assertEqual(result["status"],"QUARANTINED")
    def test_exhaustion_and_no_progress(self):
        for replace in (lambda m,*_:m,lambda m,*_:m+b"x"):
            result=repair_loop(self.text,self.windows,b"bad",self.report,replace)
            self.assertEqual(result["status"],"QUARANTINED")
            self.assertLessEqual(len(result["history"]),3)
