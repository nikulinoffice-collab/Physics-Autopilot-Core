"""Conservative admission check for owner-attested OCI free tenancy.
An attestation is not a provider API/billing verification; no resources are
provisioned. Expired, unknown, paid or oversized plans cannot pass.
"""
from physics_autopilot.core.contracts import (
    obj, enum, boolean, integer, digest, require, ident,
)

FIELDS=obj({
    "schema_version":integer(1,1),
    "provider":enum("oci"),
    "shape":enum("VM.Standard.A1.Flex"),
    "account_mode":enum("free_tenancy"),
    "owner_verified":boolean,
    "always_free_confirmed":boolean,
    "trial_credit_required":boolean,
    "expected_monthly_cost_microdollars":integer(0,0),
    "total_a1_ocpu":integer(1,2),
    "total_a1_ram_gib":integer(1,12),
    "total_block_storage_gb":integer(1,200),
    "resource_evidence_sha256":digest,
    "issued_at":integer(),
    "expires_at":integer(),
})

def validate_attestation(plan,now):
    integer()(now)
    FIELDS(plan)
    require(plan["owner_verified"] and plan["always_free_confirmed"]
            and not plan["trial_credit_required"],"free-only owner attestation required")
    require(plan["issued_at"]<=now<plan["expires_at"]
            and 0<plan["expires_at"]-plan["issued_at"]<=86400,
            "attestation missing, future, stale or overlong")
    require(plan["total_a1_ocpu"]*744<=1500
            and plan["total_a1_ram_gib"]*744<=9000,"free A1 monthly usage exceeds limit")
    return True
