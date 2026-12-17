import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from deploy.p1 import admin
from physics_autopilot.core.contracts import ContractError,sha256

class AdminTests(unittest.TestCase):
    def test_owner_state_atomic_and_private(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            self.assertTrue(admin.load(root)["paused"])
            state={"active":{"commit":"x","image":"y"},"previous":None,"paused":False}
            admin.save(root,state)
            self.assertEqual(admin.load(root),state)
            self.assertEqual((root/"activation.json").stat().st_mode&0o777,0o600)
            (root/"activation.json").chmod(0o644)
            with self.assertRaises(ContractError): admin.load(root)

    def test_attestation_bound_to_local_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); evidence=root/"resource-evidence"
            evidence.write_bytes(b"synthetic owner evidence")
            evidence.chmod(0o600)
            p=dict(schema_version=1,provider="oci",shape="VM.Standard.A1.Flex",
                account_mode="free_tenancy",owner_verified=True,
                always_free_confirmed=True,trial_credit_required=False,
                expected_monthly_cost_microdollars=0,total_a1_ocpu=2,
                total_a1_ram_gib=12,total_block_storage_gb=50,
                resource_evidence_sha256=sha256(evidence.read_bytes()),
                issued_at=100,expires_at=1000)
            path=root/"free-plan.json"; path.write_text(json.dumps(p)); path.chmod(0o600)
            admin.check_plan(root,200)
            evidence.write_bytes(b"changed")
            with self.assertRaises(ContractError): admin.check_plan(root,200)
            evidence.unlink()
            with self.assertRaises(FileNotFoundError): admin.check_plan(root,200)

    def test_failed_health_attempt_cleans_container(self):
        import subprocess
        failure=subprocess.TimeoutExpired("docker",60)
        with patch.object(admin.subprocess,"run",side_effect=[failure,None]) as mock:
            with self.assertRaises(subprocess.TimeoutExpired):
                admin.check_health({"image":"sha256:"+"a"*64})
            self.assertEqual(mock.call_count,2)
            launch,cleanup=[c.args[0] for c in mock.call_args_list]
            self.assertIn("--network",launch)
            self.assertIn("none",launch)
            self.assertEqual(cleanup[:3],["docker","rm","-f"])
            self.assertEqual(cleanup[3],launch[launch.index("--name")+1])
