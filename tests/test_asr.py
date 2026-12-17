import unittest
from physics_autopilot.media.asr import compare
class ASRTests(unittest.TestCase):
    def test_exact_and_number(self):
        self.assertEqual(compare("Minus twenty meters.","minus 20 meters")["comparison"],"MATCH")
    def test_defects(self):
        for observed in ("twenty meters","minus ten meters","minus twenty seconds","minus twenty meters not","minus twenty","-20 meters"):
            self.assertEqual(compare("minus twenty meters",observed)["comparison"],"MISMATCH")
    def test_no_release(self):
        for observed in ("","é","minus twenty meters"):
            self.assertEqual(compare("minus twenty meters",observed)["release_verdict"],"UNKNOWN")
