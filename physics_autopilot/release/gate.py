"""Independent, synthetic-only release decision evaluator (R02/R04/R05).
HMAC keys here model authenticated writes in offline fixtures; they are not a
production trust infrastructure. No external publication capability exists.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import hmac
from physics_autopilot.core.contracts import (
    Record, ContractError, REQUIRED_GATES, canonical, expect, integer,
    require, sha256, verify_artifacts,
)

def _key(key):
    require(type(key) is bytes and len(key) >= 32, "invalid fixture signing key")
    return key

def _signature(kind, payload, key):
    unsigned = {k: v for k, v in payload.items() if k != "signature"}
    body = canonical({"kind": kind, "schema_version": 1, "payload": unsigned})
    return hmac.new(_key(key), body, hashlib.sha256).hexdigest()

def sign_fixture_report(payload, key):
    """Test helper; never pass reviewer keys to a producer in production."""
    p = dict(payload)
    p["signature"] = _signature("QAReport", p, key)
    return Record.make("QAReport", p)

def fixture_policy(channel_id, reviewers, expires_at, *, public_enabled=False):
    return Record.make("Policy", {"policy_id": "fixture-policy", "revision": 1,
        "channel_id": channel_id, "public_enabled": public_enabled,
        "reviewers": reviewers, "expires_at": expires_at})

@dataclass(frozen=True, slots=True)
class GateResult:
    fixture_allowed: bool
    reason: str
    decision: Record | None = None

    @property
    def public_authorized(self):
        return False

class OfflineReleaseGate:
    def __init__(self, reviewer_keys, gate_key):
        require(type(reviewer_keys) is dict, "reviewer trust registry required")
        self._keys = {name: _key(key) for name, key in reviewer_keys.items()}
        self._gate_key = _key(gate_key)
        require(self._gate_key not in self._keys.values(), "gate key must be independent")
        require(len(set(self._keys.values())) == len(self._keys),
                "distinct reviewer identities require distinct keys")

    def evaluate(self, *, final_media, blobs, policy, consent, reports,
                 evidence, now, scope="fixture_only"):
        """Every failed/unknown/malformed check returns denial, never a public permit."""
        try:
            require(scope == "fixture_only", "external visibility is disabled")
            integer()(now)
            media = expect(final_media, "FinalMedia")
            p = expect(policy, "Policy")
            c = expect(consent, "Consent")
            require(media["synthetic"], "native release not implemented")
            require(p["public_enabled"] is False, "public flag forbidden in offline core")
            require(now < p["expires_at"], "expired policy")
            require(c["scope"] == scope and c["channel_id"] == p["channel_id"]
                    and c["policy_digest"] == policy.digest
                    and c["issued_at"] <= now < c["expires_at"]
                    and c["revoked"] is False, "consent mismatch")
            verify_artifacts(final_media, blobs)
            require(type(reports) in (list, tuple) and len(reports) == len(REQUIRED_GATES),
                    "incomplete/extra gate reports")
            require(type(evidence) is dict, "evidence map required")
            seen = {}
            covered = set()
            expiry = min(p["expires_at"], c["expires_at"])
            for report in reports:
                q = expect(report, "QAReport")
                gate = q["gate_id"]
                require(gate in REQUIRED_GATES and gate not in seen, "duplicate/unexpected gate")
                require(q["job_id"] == media["job_id"] and q["revision"] == media["revision"]
                        and q["artifact_digest"] == final_media.digest
                        and q["policy_digest"] == policy.digest, "report binding mismatch")
                expected = p["reviewers"][gate]
                require(q["checker_id"] == expected["checker_id"]
                        and q["checker_version"] == expected["checker_version"]
                        and q["checker_id"] != media["producer_id"], "reviewer identity mismatch")
                require(q["checker_id"] in self._keys, "untrusted reviewer")
                require(hmac.compare_digest(q["signature"], _signature(
                    "QAReport", q, self._keys[q["checker_id"]])), "invalid report authentication")
                require(q["status"] == "PASS" and not q["blocking_issues"], "blocking QA evidence")
                require(q["issued_at"] <= now < q["expires_at"], "stale or future QA")
                for d in q["evidence_digests"]:
                    require(d in evidence and sha256(evidence[d]) == d,
                            "missing or altered evidence bytes")
                    covered.add(d)
                seen[gate] = report.digest
                expiry = min(expiry, q["expires_at"])
            require(set(seen) == set(REQUIRED_GATES) and set(evidence) == covered,
                    "inconsistent evidence coverage")
            payload = {"job_id": media["job_id"], "revision": media["revision"],
                       "channel_id": p["channel_id"], "media_digest": final_media.digest,
                       "metadata_digest": media["metadata_digest"], "policy_digest": policy.digest,
                       "consent_id": c["consent_id"],
                       "report_digests": [seen[g] for g in REQUIRED_GATES],
                       "scope": "fixture_only", "issued_at": now, "expires_at": expiry}
            payload["signature"] = _signature("ReleaseDecision", payload, self._gate_key)
            return GateResult(True, "synthetic fixture only", Record.make("ReleaseDecision", payload))
        except (ContractError, TypeError, KeyError, AttributeError, OverflowError):
            return GateResult(False, "release denied: invalid, missing or blocking evidence")
