"""Offline provenance guard: exact adopted source bytes and original MIT notices."""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\x00" + data,
                        usedforsecurity=False).hexdigest()

class ProvenanceTests(unittest.TestCase):
    def test_vendored_sources_and_notices_match_pinned_blobs(self):
        m = json.loads((ROOT / "third_party/provenance.json").read_text())
        self.assertEqual(len(m["sources"]), 5)
        self.assertEqual({s["key"] for s in m["sources"]}, {"CB", "C2V", "M2M", "EM"})
        for source in m["sources"]:
            with self.subTest(source=source["destination"]):
                self.assertEqual(source["license"], "MIT")
                self.assertEqual(git_blob((ROOT/source["destination"]).read_bytes()),
                                 source["destination_blob"])
                notice = (ROOT/source["license_file"]).read_bytes()
                self.assertTrue(notice.startswith(b"MIT License"))
                self.assertEqual(git_blob(notice), source["license_blob"])
        self.assertEqual(len(m["excluded"]), 1)
        self.assertIn("datqg0/", m["excluded"][0]["repository"])

if __name__ == "__main__":
    unittest.main()
