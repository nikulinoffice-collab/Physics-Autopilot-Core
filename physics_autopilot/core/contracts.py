"""Versioned, strict, immutable offline contracts for PA-CS-001 (R01/R02/R10).
Python canonical JSON v1 is a project-specific encoding, not an RFC 8785 claim.
No expressions, external code, credentials or runtime network access.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import math
import re
from typing import Callable

MAX_RECORD_BYTES = 1_048_576
GATES = tuple(f"G{i:02}" for i in range(1, 17))
REQUIRED_GATES = GATES[:14]
UNITS = ("1", "m", "s", "m/s", "m/s^2", "kg", "N", "J", "W", "Pa",
         "Hz", "rad", "kg/m^3", "C", "V", "A", "T", "K")

class ContractError(ValueError):
    """Malformed or unsupported input; never a successful evidence status."""

def require(condition, message):
    if not condition:
        raise ContractError(message)

def canonical(value) -> bytes:
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=True, allow_nan=False).encode("ascii")
    except (TypeError, ValueError, OverflowError) as exc:
        raise ContractError("noncanonical JSON") from exc

def sha256(data: bytes) -> str:
    require(type(data) is bytes, "exact bytes required")
    return hashlib.sha256(data).hexdigest()

def digest_json(value) -> str:
    return sha256(canonical(value))

def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result

def _bad_constant(value):
    raise ContractError("nonfinite JSON value")

def decode(data):
    require(type(data) is bytes and 0 < len(data) <= MAX_RECORD_BYTES,
            "invalid record size/type")
    try:
        return json.loads(data, object_pairs_hook=_unique_pairs,
                          parse_constant=_bad_constant)
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise ContractError("invalid JSON record") from exc

def text(maximum=8192):
    def check(v):
        require(type(v) is str and 0 < len(v) <= maximum and bool(v.strip())
                and "\x00" not in v, "invalid text")
    return check

def ident(v):
    require(type(v) is str and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}", v)
            is not None, "invalid identifier")

def digest(v):
    require(type(v) is str and re.fullmatch(r"[0-9a-f]{64}", v) is not None,
            "invalid SHA-256")

def integer(low=0, high=2**53-1):
    def check(v):
        require(type(v) is int and low <= v <= high, "invalid integer")
    return check

def number(low, high):
    def check(v):
        require(type(v) in (int, float) and low <= v <= high
                and math.isfinite(v), "invalid finite number")
    return check

def boolean(v):
    require(type(v) is bool, "boolean required")

def enum(*choices):
    def check(v):
        require(type(v) is str and v in choices, "unknown enum value")
    return check

def nullable(check):
    def validate(v):
        if v is not None:
            check(v)
    return validate

def array(check, minimum=0, maximum=256, unique=False):
    def validate(v):
        require(type(v) is list and minimum <= len(v) <= maximum, "invalid list")
        for item in v:
            check(item)
        if unique:
            require(len({canonical(x) for x in v}) == len(v), "duplicate list item")
    return validate

def obj(fields):
    def validate(v):
        require(type(v) is dict and set(v) == set(fields), "unknown or missing fields")
        for name, check in fields.items():
            try:
                check(v[name])
            except ContractError as exc:
                raise ContractError(f"{name}: {exc}") from exc
    return validate

def unique_ids(items, field):
    values = [x[field] for x in items]
    require(len(values) == len(set(values)), f"duplicate {field}")
    return set(values)

def url(v):
    text(2048)(v)
    require(v.startswith("https://") and "@" not in v and not any(c.isspace() for c in v),
            "HTTPS source locator required; retrieval is not implied")

stamp = integer(0)
revision = integer(1, 1_000_000)
identifier_list = array(ident, 1, 256, True)
digest_list = array(digest, 1, 256, True)
assumptions = array(text(512), 0, 64)
status = enum("PASS", "FAIL", "UNKNOWN")
job = {"job_id": ident, "revision": revision}
quantity = obj({"value": number(-1e9, 1e9), "unit": enum(*UNITS)})

# Initial qualified-schema candidates only. Numerical qualification is P2.
FAMILIES = {
    "uniform_motion": {"x0": ("m", -1e4, 1e4), "velocity": ("m/s", -300, 300)},
    "constant_acceleration": {"x0": ("m", -1e4, 1e4),
                              "velocity": ("m/s", -300, 300),
                              "acceleration": ("m/s^2", -100, 100)},
    "free_fall": {"height": ("m", 0.001, 1e4), "gravity": ("m/s^2", 0.01, 100)},
    "newton2": {"mass": ("kg", 0.001, 1e6), "net_force": ("N", -1e6, 1e6)},
    "work_energy": {"force": ("N", -1e6, 1e6), "displacement": ("m", -1e4, 1e4)},
}
SCHEMAS: dict[str, Callable] = {
    "TopicSpec": obj({"topic_id": ident, "objectives": array(text(1024), 1, 16, True),
                      "level": enum("school", "intro_university"), "language": ident,
                      "prerequisites": array(ident, 0, 64, True), "novelty_rationale": text()}),
    "EvidenceBundle": obj({**job, "sources": array(obj({
        "source_id": ident, "url": url, "retrieved_at": stamp,
        "rights": enum("allowed", "unknown", "restricted"),
        "content_digest": nullable(digest)}), 1, 128),
        "claims": array(obj({"claim_id": ident, "source_ids": identifier_list,
                             "assumptions": assumptions}), 1, 256)}),
    "ReviewedLesson": obj({**job, "topic_digest": digest, "evidence_digest": digest,
        "segments": array(obj({"segment_id": ident, "text": text(),
                               "claim_ids": identifier_list}), 1, 128),
        "claims": array(obj({"claim_id": ident, "statement": text(),
                             "assumptions": assumptions}), 1, 256),
        "formulas": array(obj({"expression": text(512), "variables": array(obj({
            "symbol": ident, "unit": enum(*UNITS)}), 1, 32)}), 0, 128),
        "reviewer_verdicts": array(obj({"checker_id": ident, "status": status,
                                      "evidence_digest": digest}), 1, 32),
        "approved_digest": digest}),
    "SceneSpec": obj({**job, "scene_id": ident, "family": enum(*FAMILIES),
        "parameters": lambda v: require(type(v) is dict, "parameter map required"),
        "claim_ids": identifier_list, "camera": enum("fixed_2d"),
        "layout": enum("diagram", "graph", "diagram_graph"),
        "duration_s": number(0.001, 600),
        "checkpoints_s": array(number(0, 600), 2, 128, True)}),
    "RenderedScene": obj({**job, "scene_digest": digest, "media_digest": digest,
        "truth_samples": array(obj({"time_s": number(0, 600),
            "values": array(quantity, 1, 16)}), 1, 128),
        "timing_digest": digest, "compiler_version": ident,
        "render_report_digest": digest, "synthetic": boolean}),
    "NarrationTrack": obj({**job, "reviewed_text_digest": digest, "voice_id": ident,
        "voice_license": text(512), "voice_model_digest": digest,
        "timecodes": array(obj({"segment_id": ident, "start_s": number(0, 1800),
                                "end_s": number(0, 1800)}), 1, 128),
        "audio_digest": digest, "transcript": text(32768)}),
    "FinalMedia": obj({**job, "producer_id": ident,
        "scene_digests": array(digest, 1, 128),
        "narration_digest": digest, "caption_digest": digest,
        "mp4_digest": digest, "metadata_digest": digest, "thumbnail_digest": digest,
        "codec_profile": enum("H264_AAC_1080P30", "SYNTHETIC"), "synthetic": boolean}),
    "QAReport": obj({**job, "gate_id": enum(*GATES), "artifact_digest": digest,
        "policy_digest": digest, "checker_id": ident, "checker_version": ident,
        "status": status, "evidence_digests": digest_list,
        "issued_at": stamp, "expires_at": stamp, "blocking_issues": array(text(512), 0, 128),
        "signature": digest}),
    "ReleaseDecision": obj({**job, "channel_id": ident, "media_digest": digest,
        "metadata_digest": digest, "policy_digest": digest, "consent_id": ident,
        "report_digests": digest_list, "scope": enum("fixture_only", "private", "public"),
        "issued_at": stamp, "expires_at": stamp, "signature": digest}),
    "PublicationReceipt": obj({**job, "intent_id": ident, "channel_id": ident,
        "session_reference_digest": digest, "remote_video_id": ident,
        "requested_visibility": enum("private", "public", "unlisted"),
        "observed_visibility": enum("private", "public", "unlisted", "unknown"),
        "processing": enum("pending", "succeeded", "failed", "unknown"),
        "readback_digest": digest, "observed_at": stamp}),
    "Policy": obj({"policy_id": ident, "revision": revision, "channel_id": ident,
        "public_enabled": boolean, "reviewers": obj({g: obj({
            "checker_id": ident, "checker_version": ident}) for g in REQUIRED_GATES}),
        "expires_at": stamp}),
    "Consent": obj({"consent_id": ident, "channel_id": ident, "scope": enum(
        "fixture_only", "private", "public"), "policy_digest": digest,
        "issued_at": stamp, "expires_at": stamp, "revoked": boolean}),
}

def _validate_payload(kind, p):
    require(type(kind) is str and kind in SCHEMAS, "unsupported record kind")
    SCHEMAS[kind](p)
    if kind == "TopicSpec":
        require(p["topic_id"] not in p["prerequisites"], "self prerequisite")
    if kind == "EvidenceBundle":
        sources = unique_ids(p["sources"], "source_id")
        unique_ids(p["claims"], "claim_id")
        for claim in p["claims"]:
            require(set(claim["source_ids"]) <= sources, "unknown source reference")
    if kind == "ReviewedLesson":
        claims = unique_ids(p["claims"], "claim_id")
        unique_ids(p["segments"], "segment_id")
        unique_ids(p["reviewer_verdicts"], "checker_id")
        for segment in p["segments"]:
            require(set(segment["claim_ids"]) <= claims, "unknown claim reference")
        for formula in p["formulas"]:
            unique_ids(formula["variables"], "symbol")
        require(all(v["status"] == "PASS" for v in p["reviewer_verdicts"]),
                "reviewed lesson must contain explicit PASS verdicts")
        require(p["approved_digest"] == digest_json({k: p[k] for k in
            ("segments", "claims", "formulas")}), "reviewed script digest mismatch")
    if kind == "SceneSpec":
        expected = FAMILIES[p["family"]]
        require(set(p["parameters"]) == set(expected), "unknown/missing physics parameter")
        for name, (unit, low, high) in expected.items():
            q = p["parameters"][name]
            obj({"value": number(low, high), "unit": enum(unit)})(q)
        points = p["checkpoints_s"]
        require(points == sorted(points) and points[0] == 0
                and points[-1] == p["duration_s"], "invalid checkpoint coverage")
        if p["family"] == "free_fall":
            h = p["parameters"]["height"]["value"]
            g = p["parameters"]["gravity"]["value"]
            require(p["duration_s"] <= math.sqrt(2*h/g) + 1e-9,
                    "free-fall duration beyond ground impact")
    if kind == "RenderedScene":
        times = [s["time_s"] for s in p["truth_samples"]]
        require(times == sorted(set(times)), "nonmonotonic truth samples")
    if kind == "NarrationTrack":
        unique_ids(p["timecodes"], "segment_id")
        last = 0
        for t in p["timecodes"]:
            require(last <= t["start_s"] < t["end_s"], "invalid audio interval")
            last = t["end_s"]
    if kind == "FinalMedia":
        require(p["synthetic"] == (p["codec_profile"] == "SYNTHETIC"),
                "synthetic media profile mismatch")
    if kind in ("QAReport", "ReleaseDecision", "Consent"):
        require(p["issued_at"] < p["expires_at"], "invalid evidence lifetime")

@dataclass(frozen=True, slots=True)
class Record:
    """Immutable canonical bytes. Direct construction validates too."""
    data: bytes

    def __post_init__(self):
        body = decode(self.data)
        require(type(body) is dict and set(body) == {"kind", "schema_version", "payload"},
                "invalid record envelope")
        require(type(body["schema_version"]) is int and body["schema_version"] == 1,
                "unsupported schema version")
        _validate_payload(body["kind"], body["payload"])
        require(canonical(body) == self.data, "noncanonical record encoding")

    @classmethod
    def make(cls, kind, payload):
        _validate_payload(kind, payload)
        return cls(canonical({"kind": kind, "schema_version": 1, "payload": payload}))

    @property
    def kind(self):
        return decode(self.data)["kind"]

    @property
    def payload(self):
        return decode(self.data)["payload"]

    @property
    def digest(self):
        return sha256(self.data)

def expect(record, kind):
    require(type(record) is Record and record.kind == kind, f"{kind} record required")
    return record.payload

def artifact_index(final_media):
    p = expect(final_media, "FinalMedia")
    index = {f"scene/{i}": d for i, d in enumerate(p["scene_digests"])}
    index.update({name: p[key] for name, key in (
        ("narration", "narration_digest"), ("captions", "caption_digest"),
        ("mp4", "mp4_digest"), ("metadata", "metadata_digest"), ("thumbnail", "thumbnail_digest"))})
    return index

def verify_artifacts(final_media, blobs):
    index = artifact_index(final_media)
    require(type(blobs) is dict and set(blobs) == set(index), "artifact coverage mismatch")
    for name, expected_digest in index.items():
        require(sha256(blobs[name]) == expected_digest, f"artifact digest mismatch: {name}")
    return True
