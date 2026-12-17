"""Deterministic P0 acceptance fixture. All evidence, reviewers and media are synthetic.
Not a physics textbook, native render, provider call or authorization to publish.
"""
from __future__ import annotations

from .contracts import Record, REQUIRED_GATES, sha256, digest_json
from physics_autopilot.media.compiler import OfflineFixtureRenderer
from physics_autopilot.release.gate import OfflineReleaseGate, fixture_policy, sign_fixture_report

FIXTURE_NOW = 100
# Deliberately public synthetic test keys; never production credentials.
FIXTURE_REVIEWER_KEYS = {"fixture-science": b"S" * 32, "fixture-media": b"M" * 32}
FIXTURE_GATE_KEY = b"G" * 32

def build_fixture():
    j = {"job_id": "fixture-job", "revision": 1}
    topic = Record.make("TopicSpec", {"topic_id": "free-fall-fixture",
        "objectives": ["Check deterministic synthetic free-fall trajectory"],
        "level": "school", "language": "en", "prerequisites": [],
        "novelty_rationale": "Synthetic acceptance fixture only."})
    evidence = Record.make("EvidenceBundle", {**j,
        "sources": [{"source_id": "fixture-source",
                     "url": "https://example.invalid/synthetic-source",
                     "retrieved_at": 1, "rights": "allowed",
                     "content_digest": sha256(b"SYNTHETIC SOURCE")}],
        "claims": [{"claim_id": "claim-1", "source_ids": ["fixture-source"],
                    "assumptions": ["constant gravity", "zero initial speed", "no drag"]}]})
    script = {
        "segments": [{"segment_id": "seg-1", "text": "The object falls in this fixture.",
                      "claim_ids": ["claim-1"]}],
        "claims": [{"claim_id": "claim-1", "statement": "Synthetic constant gravity example.",
                    "assumptions": ["zero drag"]}],
        "formulas": [{"expression": "y = h - g*t*t/2",
                      "variables": [{"symbol": "y", "unit": "m"},
                                    {"symbol": "h", "unit": "m"},
                                    {"symbol": "g", "unit": "m/s^2"},
                                    {"symbol": "t", "unit": "s"}]}]}
    lesson = Record.make("ReviewedLesson", {**j, **script, "topic_digest": topic.digest,
        "evidence_digest": evidence.digest, "approved_digest": digest_json(script),
        "reviewer_verdicts": [{"checker_id": "fixture-science", "status": "PASS",
                               "evidence_digest": sha256(b"SYNTHETIC REVIEW")}]})
    scene = Record.make("SceneSpec", {**j, "scene_id": "scene-1", "family": "free_fall",
        "parameters": {"height": {"value": 20, "unit": "m"},
                       "gravity": {"value": 10, "unit": "m/s^2"}},
        "claim_ids": ["claim-1"], "camera": "fixed_2d", "layout": "diagram_graph",
        "duration_s": 2, "checkpoints_s": [0, 1, 2]})
    rendered = OfflineFixtureRenderer().render(scene)
    blobs = {"scene/0": rendered.media, "narration": b"SYNTHETIC NOT AUDIO",
             "captions": b"SYNTHETIC CAPTIONS", "mp4": b"SYNTHETIC NOT MP4",
             "metadata": b"SYNTHETIC METADATA", "thumbnail": b"SYNTHETIC NOT IMAGE"}
    narration = Record.make("NarrationTrack", {**j,
        "reviewed_text_digest": lesson.payload["approved_digest"], "voice_id": "fixture-voice",
        "voice_license": "synthetic fixture only", "voice_model_digest": sha256(b"NO MODEL"),
        "timecodes": [{"segment_id": "seg-1", "start_s": 0, "end_s": 2}],
        "audio_digest": sha256(blobs["narration"]), "transcript": script["segments"][0]["text"]})
    media = Record.make("FinalMedia", {**j, "producer_id": "fixture-producer",
        "scene_digests": [sha256(blobs["scene/0"])], "narration_digest": sha256(blobs["narration"]),
        "caption_digest": sha256(blobs["captions"]), "mp4_digest": sha256(blobs["mp4"]),
        "metadata_digest": sha256(blobs["metadata"]), "thumbnail_digest": sha256(blobs["thumbnail"]),
        "codec_profile": "SYNTHETIC", "synthetic": True})
    reviewers = {g: {"checker_id": "fixture-science" if i < 6 else "fixture-media",
                      "checker_version": "fixture-v1"} for i, g in enumerate(REQUIRED_GATES)}
    policy = fixture_policy("fixture-channel", reviewers, 200)
    consent = Record.make("Consent", {"consent_id": "fixture-consent",
        "channel_id": "fixture-channel", "scope": "fixture_only", "policy_digest": policy.digest,
        "issued_at": 1, "expires_at": 200, "revoked": False})
    reports, qa_evidence = [], {}
    for g, reviewer in reviewers.items():
        data = ("SYNTHETIC ONLY: " + g).encode("ascii")
        d = sha256(data)
        qa_evidence[d] = data
        reports.append(sign_fixture_report({**j, "gate_id": g, "artifact_digest": media.digest,
            "policy_digest": policy.digest, **reviewer, "status": "PASS",
            "evidence_digests": [d], "issued_at": 2, "expires_at": 180, "blocking_issues": []},
            FIXTURE_REVIEWER_KEYS[reviewer["checker_id"]]))
    receipt = Record.make("PublicationReceipt", {**j, "intent_id": "fixture-intent",
        "channel_id": "fixture-channel", "session_reference_digest": sha256(b"NO SESSION"),
        "remote_video_id": "fixture-no-remote", "requested_visibility": "private",
        "observed_visibility": "unknown", "processing": "unknown",
        "readback_digest": sha256(b"NO REMOTE READBACK"), "observed_at": 100})
    gate = OfflineReleaseGate(FIXTURE_REVIEWER_KEYS, FIXTURE_GATE_KEY)
    inputs = {"final_media": media, "blobs": blobs, "policy": policy, "consent": consent,
              "reports": reports, "evidence": qa_evidence, "now": FIXTURE_NOW}
    return {"topic": topic, "sources": evidence, "lesson": lesson, "scene": scene,
            "rendered": rendered, "narration": narration, "receipt": receipt,
            "gate": gate, "gate_inputs": inputs}
