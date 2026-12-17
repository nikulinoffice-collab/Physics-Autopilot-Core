from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import unittest
from physics_autopilot.core.artifacts import JobArtifacts
from physics_autopilot.core.contracts import ContractError,sha256

class ArtifactTests(unittest.TestCase):
    def test_roundtrip_concurrent_immutable_and_scope(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            a=JobArtifacts(root,"job-a",1)
            b=JobArtifacts(root,"job-b",1)
            c=JobArtifacts(root,"job-a",2)
            with ThreadPoolExecutor(max_workers=8) as pool:
                keys=list(pool.map(a.put,[b"same"]*16))
            self.assertEqual(len(set(keys)),1)
            self.assertEqual(a.get(keys[0]),b"same")
            self.assertEqual(JobArtifacts(root,"job-a",1).get(keys[0]),b"same")
            for store in (b,c):
                with self.assertRaises(FileNotFoundError):
                    store.get(keys[0])
            self.assertEqual(list((root/a.scope).iterdir()),[root/a.scope/keys[0]])

    def test_bad_path_and_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            with self.assertRaises(ContractError):
                JobArtifacts(root,"../evil",1)
            a=JobArtifacts(root,"job",1)
            with self.assertRaises(ContractError):
                a.get("../evil")
            (root/a.scope).symlink_to(root,target_is_directory=True)
            with self.assertRaises(OSError):
                a.put(b"x")

    def test_modified_bytes_and_symlink_object_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            a=JobArtifacts(root,"job",1)
            key=a.put(b"original")
            path=root/a.scope/key
            path.write_bytes(b"tampered")
            with self.assertRaises(ContractError):
                a.get(key)
            with self.assertRaises(ContractError):
                a.put(b"original")
            path.unlink()
            path.symlink_to(root/"other")
            with self.assertRaises(OSError):
                a.put(b"original")

    def test_public_directory_refused(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            root.chmod(0o755)
            with self.assertRaises(ContractError):
                JobArtifacts(root,"job",1).put(b"x")
