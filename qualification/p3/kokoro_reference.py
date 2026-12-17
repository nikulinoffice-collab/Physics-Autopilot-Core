"""Trusted isolated full reference with neural CPU speech; no release QA."""
import json
import sys
import time
from pathlib import Path
from physics_autopilot.media.kokoro import KokoroSynthesizer
from qualification.p1.render_reference import main
start=time.monotonic()
engine=KokoroSynthesizer()
print("KOKORO_LOAD",json.dumps({"seconds":round(time.monotonic()-start,3),
    "metadata":engine.metadata}),file=sys.stderr)
main(engine.synthesize,engine.metadata)
print("KOKORO_REFERENCE_PASS",round(time.monotonic()-start,3),file=sys.stderr)
