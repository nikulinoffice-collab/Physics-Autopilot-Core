import tempfile,unittest
from pathlib import Path
from qualification.p3.audio_checkpoint import commit,load,sha
class AudioCheckpointTests(unittest.TestCase):
    def test_resume_and_changed_artifact_hold(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"out";root.mkdir();src=Path(d)/"source";src.mkdir();stage=root/"seeded";stage.mkdir()
            for folder in (src,stage):
                for name in ("reference.mp4","manifest.json","asr-report.json"):
                    (folder/name).write_bytes((folder.name+name).encode())
            h=[{"attempt":0,"media_sha256":sha(stage/"reference.mp4"),"manifest_sha256":sha(stage/"manifest.json"),"report_sha256":sha(stage/"asr-report.json"),"defects":[2,3]}]
            commit(root,src,stage,h)
            self.assertEqual(load(root,src),(stage,h))
            (root/"repair-1-input").mkdir()
            with self.assertRaises(ValueError):load(root,src)
            (root/"repair-1-input").rmdir()
            (stage/"asr-report.json").write_bytes(b"changed")
            with self.assertRaises(ValueError):load(root,src)
