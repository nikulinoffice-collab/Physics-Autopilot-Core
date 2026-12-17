"""Typed renderer port and deterministic synthetic free-fall fixture (R10/R11).
No Manim execution, no MP4 claim, no dynamic Python/LaTeX, no host fallback.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol
from physics_autopilot.core.contracts import Record, expect, require, canonical, sha256

@dataclass(frozen=True, slots=True)
class RenderFixture:
    record: Record
    media: bytes
    timing: bytes
    report: bytes

class RendererPort(Protocol):
    def render(self, scene: Record) -> RenderFixture: ...

class OfflineFixtureRenderer:
    def render(self, scene: Record) -> RenderFixture:
        spec = expect(scene, "SceneSpec")
        require(spec["family"] == "free_fall", "only free_fall fixture implemented")
        h = spec["parameters"]["height"]["value"]
        g = spec["parameters"]["gravity"]["value"]
        samples = []
        for t in spec["checkpoints_s"]:
            samples.append({"time_s": t, "values": [
                {"value": max(0.0, h - 0.5*g*t*t), "unit": "m"},
                {"value": -g*t, "unit": "m/s"}]})
        media = canonical({"synthetic": True, "format": "NOT_VIDEO",
                           "scene_digest": scene.digest, "samples": samples})
        timing = canonical({"synthetic": True, "checkpoints_s": spec["checkpoints_s"]})
        report = canonical({"synthetic": True, "native_render": False, "science_qa": "UNKNOWN"})
        record = Record.make("RenderedScene", {
            "job_id": spec["job_id"], "revision": spec["revision"], "scene_digest": scene.digest,
            "media_digest": sha256(media), "truth_samples": samples, "timing_digest": sha256(timing),
            "compiler_version": "offline-fixture-v1", "render_report_digest": sha256(report),
            "synthetic": True})
        return RenderFixture(record, media, timing, report)
