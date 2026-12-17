import tempfile
from pathlib import Path
import unittest
import wave
import math
from physics_autopilot.media.kokoro import validate_narration,wav_observation,verify_assets,RATE
from physics_autopilot.core.contracts import ContractError

class KokoroContractTests(unittest.TestCase):
    def test_exact_english_text_and_no_raw_markup(self):
        value="The velocity is minus twenty meters per second."
        self.assertEqual(validate_narration(value),value)
        for v in ("","[[1]] text","v=-gt","<speak>Hi</speak>","x"*401," \nHello","123","é"):
            with self.subTest(v=v),self.assertRaises(ContractError):validate_narration(v)

    def test_missing_and_modified_model_refuse_before_native_import(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            with self.assertRaises(ContractError):verify_assets(root)
            (root/"kokoro-v1_0.pth").write_bytes(b"not weights")
            with self.assertRaises(ContractError):verify_assets(root)

    def test_pcm_observations_and_silence_clip_denial(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"a.wav"
            def write(values):
                with wave.open(str(path),"wb") as w:
                    w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE)
                    w.writeframes(b"".join(x.to_bytes(2,"little",signed=True) for x in values))
            write([int(2000*math.sin(i/30)) for i in range(RATE)])
            report=wav_observation(path)
            self.assertEqual(report["frames"],RATE)
            self.assertEqual(report["duration_s"],1)
            for value in (0,32767):
                write([value]*RATE)
                with self.assertRaises(ContractError):wav_observation(path)
