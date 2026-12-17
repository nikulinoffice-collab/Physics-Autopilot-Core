import unittest
from physics_autopilot.media.asr import compare
class ASRTests(unittest.TestCase):
    def test_exact_and_number(self):
        self.assertEqual(compare("Minus twenty meters.","minus 20 meters")["comparison"],"MATCH")
    def test_defects(self):
        for observed in ("twenty meters","minus ten meters","minus twenty seconds","minus twenty meters not","minus twenty"):
            self.assertEqual(compare("minus twenty meters",observed)["comparison"],"MISMATCH")
    def test_no_release(self):
        for observed in ("","é","minus twenty meters"):
            self.assertEqual(compare("minus twenty meters",observed)["release_verdict"],"UNKNOWN")

    def test_scientific_forms(self):
        for a,b in (("minus twenty three meters","-23 meters"),
                    ("one hundred and forty two","142"),
                    ("nine point eight one meters","9.81 meters"),
                    ("one over two","1/2"),("seconds squared","seconds ^2"),
                    ("ten to the power of three","10^3")):
            with self.subTest(a=a,b=b):self.assertEqual(compare(a,b)["comparison"],"MATCH")
        for a,b in (("nine point eight one","9.18"),("one over two","2/1"),
                    ("seconds squared","seconds"),("minus twenty","20"),
                    ("1,000","1 000"),("ten meters","ten seconds"),
                    ("one hundred","one zero zero"),("one hundred and","100")):
            with self.subTest(a=a,b=b):self.assertNotEqual(compare(a,b)["comparison"],"MATCH")
