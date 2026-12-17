import math
from pathlib import Path
import tempfile
import unittest
import wave

from physics_autopilot.media.reuse import (
    parse_narration, frame_plan, classify_render_error,
    inspect_trusted_template, check_wav_duration,
)

class ReuseTests(unittest.TestCase):
    def test_cues_clean_and_offsets(self):
        clean, offsets = parse_narration("The [[1]] force is [[2]] constant.")
        self.assertEqual(clean, "The force is constant.")
        self.assertEqual(offsets, {1: 4, 2: 13})

    def test_plain_narration(self):
        self.assertEqual(parse_narration("Force is constant."), ("Force is constant.", {}))

    def test_invalid_cues(self):
        for text in ("[[0]] force", "[[999999]] force", "[[2]] force",
                     "[[1]] force [[1]] again", "a[[1]] b", "[[1]]",
                     "[[beat]] force", "x [[unknown]] y", ""):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_narration(text)

    def test_frame_coverage(self):
        durations = [1, 8, 2]
        plan = frame_plan(durations)
        self.assertEqual({i for i, t in plan}, {0, 1, 2})
        for i, t in plan:
            self.assertLessEqual(sum(durations[:i]), t)
            self.assertLess(t, sum(durations[:i+1]))

    def test_bad_frame_plan(self):
        for value in ([], [True], [math.nan], [math.inf], [-1], [0.01], [601], [2]*65):
            with self.subTest(value=value), self.assertRaises(ValueError):
                frame_plan(value)

    def test_diagnostics(self):
        self.assertEqual(classify_render_error("ImportError: No module named manim"),
                         ("ImportError", "manim_import_error"))
        self.assertEqual(classify_render_error("unrecognized failure"), ("Unknown", "general"))
        with self.assertRaises(ValueError):
            classify_render_error("x"*2049)

    def test_ast_inspection_does_not_execute(self):
        result = inspect_trusted_template("raise RuntimeError('not executed')\nclass Test(Scene):\n    def construct(self):\n        MathTex('x')\n        self.wait(1)")
        self.assertEqual(result["complexity"], {"scene_classes": 1, "tex_calls": 1, "wait_calls": 1})
        self.assertEqual(len(result["non_raw_tex"]), 1)

    def test_wav_match_and_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "fixture.wav"
            with wave.open(str(path), "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(8000)
                w.writeframes(b"\x00\x00"*8000)
            self.assertTrue(check_wav_duration(path, 1)["duration_match"])
            self.assertFalse(check_wav_duration(path, 2)["duration_match"])
            with self.assertRaises(ValueError):
                check_wav_duration(path, math.nan)
            data = path.read_bytes()
            path.write_bytes(data[:-8])
            with self.assertRaises(ValueError):
                check_wav_duration(path, 1)

if __name__ == "__main__":
    unittest.main()
