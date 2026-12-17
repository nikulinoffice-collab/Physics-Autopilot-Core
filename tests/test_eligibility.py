from unittest import TestCase
from physics_autopilot.ops.eligibility import validate_attestation
from physics_autopilot.core.contracts import ContractError,sha256

def plan():
    return dict(schema_version=1,provider="oci",shape="VM.Standard.A1.Flex",
                account_mode="free_tenancy",owner_verified=True,
                always_free_confirmed=True,trial_credit_required=False,
                expected_monthly_cost_microdollars=0,total_a1_ocpu=2,
                total_a1_ram_gib=12,total_block_storage_gb=100,
                resource_evidence_sha256=sha256(b"synthetic test evidence only"),
                issued_at=100,expires_at=1000)

class EligibilityTests(TestCase):
    def test_strict_valid_owner_attestation(self):
        self.assertTrue(validate_attestation(plan(),200))

    def test_unverified_paid_trial_or_overquota_blocked(self):
        for change in ({"owner_verified":False},{"always_free_confirmed":False},
            {"trial_credit_required":True},{"account_mode":"payg"},
            {"expected_monthly_cost_microdollars":1},{"total_a1_ocpu":3},
            {"total_a1_ram_gib":13},{"total_block_storage_gb":201},
            {"total_a1_ocpu":True},{"resource_evidence_sha256":None},
            {"unknown_field":True}):
            with self.subTest(change=change),self.assertRaises(ContractError):
                validate_attestation({**plan(),**change},200)

    def test_expired_future_and_missing_records_blocked(self):
        for p,now in ((plan(),1000),(plan(),99),
            ({**plan(),"expires_at":90000},200),({},200)):
            with self.assertRaises(ContractError):
                validate_attestation(p,now)
