"""Bounded offline adapters for selected upstream functions (IM-03/10/12/16/20).
These helpers provide observations, never a QA PASS or release authorization.
"""
from __future__ import annotations

import ast
import math
import re
import wave
from pathlib import Path
from physics_autopilot._vendor import cues, sampling, diagnostics, scene_lint, audio

def _finite(value, low, high):
    if type(value) not in (int, float) or not low <= value <= high:
        raise ValueError("number outside candidate bounds")
    if not math.isfinite(value):
        raise ValueError("nonfinite number")
    return float(value)

def parse_narration(text: str):
    """Return clean narration and bounded cue offsets; no inferred speech timing."""
    if type(text) is not str or not 1 <= len(text) <= 8192:
        raise ValueError("invalid narration length")
    # Only explicit numbered markers, no hidden instructions or pause/chapter syntax.
    markers = list(re.finditer(r"\[\[([1-9][0-9]{0,2})\]\]", text))
    ids = [int(m.group(1)) for m in markers]
    if len(ids) > 64 or ids != list(range(1, len(ids) + 1)):
        raise ValueError("cue IDs must be unique and sequential")
    residual = re.sub(r"\[\[([1-9][0-9]{0,2})\]\]", "", text)
    if "[[" in residual or "]]" in residual:
        raise ValueError("unsupported cue marker")
    for marker in markers:
        if marker.start() and not text[marker.start()-1].isspace():
            raise ValueError("cue must start at a word boundary")
        if not re.match(r"\s*\w", text[marker.end():]):
            raise ValueError("cue must precede a word")
    clean, offsets = cues.parse_cues(text)
    if not clean.strip() or set(offsets) != set(ids) or any(
        not 0 <= off < len(clean) or not clean[off].isalnum() and clean[off] != "_"
        for off in offsets.values()
    ):
        raise ValueError("invalid cleaned narration")
    return clean, offsets

def frame_plan(durations):
    """Use upstream boundary/midpoint sampling separately for every scene.
    A nonempty plan is not proof of visual correctness; event samples and full
    decode are required at P3. Durations must be measured, not estimated.
    """
    if type(durations) not in (tuple, list) or not 1 <= len(durations) <= 64:
        raise ValueError("invalid scene count")
    values = [_finite(d, 1, 600) for d in durations]
    if sum(values) > 1800:
        raise ValueError("duration exceeds candidate bound")
    plan = []
    offset = 0.0
    for index, duration in enumerate(values):
        points = sampling._segment_boundary_timestamps(
            [{"actual_duration_sec": duration, "text": ""}], max_frames=3)
        if not points or any(not 0 <= t < duration for t, _, _ in points):
            raise ValueError("upstream sample outside scene")
        plan.extend((index, offset + t) for t, _, _ in points)
        offset += duration
    return tuple(plan)

def classify_render_error(message: str):
    """Advisory classification only. No raw log in return, no suggested code execution."""
    if type(message) is not str or not 1 <= len(message) <= 2048:
        raise ValueError("invalid diagnostic length")
    kind, category, _ = diagnostics.ErrorClassifier().classify_error(message)
    return kind, category

def inspect_trusted_template(source: str):
    """AST observations for trusted compiler templates, never a sandbox or execution."""
    if type(source) is not str or not 1 <= len(source) <= 32768:
        raise ValueError("invalid template length")
    tree = ast.parse(source)
    return {"complexity": scene_lint.scene_complexity(tree),
            "non_raw_tex": scene_lint.non_raw_tex_calls(source, tree)}

def check_wav_duration(path: Path, expected_seconds, tolerance_seconds=0.05):
    """Duration observation for a trusted per-job PCM WAV; not full audio QA.
    Caller must supply a trusted isolated artifact path. No filesystem security
    or scientific/ASR correctness is established here.
    """
    expected = _finite(expected_seconds, 0.001, 1800)
    tolerance = _finite(tolerance_seconds, 0, 0.1)
    if not isinstance(path, Path) or path.is_symlink() or not path.is_file():
        raise ValueError("not a regular WAV")
    if path.stat().st_size > 64 * 1024 * 1024:
        raise ValueError("WAV exceeds candidate limit")
    with wave.open(str(path), "rb") as wav:
        frames = wav.getnframes()
        width = wav.getsampwidth() * wav.getnchannels()
        if not 1 <= frames or wav.getframerate() <= 0 or wav.getcomptype() != "NONE":
            raise ValueError("invalid PCM WAV")
        remaining = frames
        while remaining:
            n = min(remaining, 4096)
            if len(wav.readframes(n)) != n * width:
                raise ValueError("truncated PCM WAV")
            remaining -= n
    result = audio.validate_audio_duration(str(path), expected, tolerance)
    return {"observed_seconds": result["audio_duration"],
            "difference_seconds": result["difference"],
            "duration_match": result["passed"]}
