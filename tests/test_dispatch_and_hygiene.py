"""Offline dispatch and source hygiene probes. Not a security sandbox."""
import ast
from pathlib import Path
import tempfile
import unittest

from physics_autopilot.core.contracts import ContractError, sha256
from physics_autopilot.core.dispatch import FixtureDispatchGuard
from physics_autopilot.core.store import FixtureQueue
from physics_autopilot.core.workflow import Job, Stage
from physics_autopilot.ai.gateway import Route, FixtureQuotaLedger, FixtureGateway

ROOT = Path(__file__).resolve().parents[1]
D = sha256(b"synthetic-input")

class DispatchTests(unittest.TestCase):
    def test_cancel_blocks_new_fixture_side_effect(self):
        with tempfile.TemporaryDirectory() as folder:
            queue = FixtureQueue(Path(folder) / "q.sqlite")
            queue.enqueue("job", 1, D)
            lease = queue.claim("job", 1, "worker", 1, 10)
            guard = FixtureDispatchGuard(Job("job", 1, 20), queue, lease)
            calls = []
            self.assertEqual(guard.dispatch(2, lambda: calls.append("one") or "OK"), "OK")
            self.assertEqual(guard.cancel().stage, Stage.CANCELLED)
            with self.assertRaises(ContractError):
                guard.dispatch(3, lambda: calls.append("not allowed"))
            self.assertEqual(calls, ["one"])
            self.assertFalse(queue.can_dispatch(lease, 3))

    def test_pause_stale_lease_and_wrong_job_reject_dispatch(self):
        with tempfile.TemporaryDirectory() as folder:
            queue = FixtureQueue(Path(folder) / "q.sqlite")
            queue.enqueue("job", 1, D)
            lease = queue.claim("job", 1, "worker", 1, 5)
            with self.assertRaises(ContractError):
                FixtureDispatchGuard(Job("wrong", 1, 20), queue, lease)
            guard = FixtureDispatchGuard(Job("job", 1, 20), queue, lease)
            with self.assertRaises(ContractError):
                guard.dispatch(6, lambda: self.fail("expired lease executed"))
            lease2 = queue.claim("job", 1, "worker2", 6, 5)
            guard2 = FixtureDispatchGuard(Job("job", 1, 20), queue, lease2)
            guard2.pause(7)
            with self.assertRaises(ContractError):
                guard2.dispatch(7, lambda: self.fail("paused job executed"))

    def test_provider_style_model_id_and_exact_route(self):
        route = Route("fixture", "account", "provider/model:free", "text",
                      100, 0, True, True, True, 2)
        ledger = FixtureQuotaLedger([route], 2)
        gateway = FixtureGateway(ledger, lambda *_: b"synthetic")
        self.assertEqual(gateway.call("a", route.key, 1, b"fixture"), b"synthetic")
        with self.assertRaises(ContractError):
            gateway.call("b", ("fixture", "account", "provider/model", "text"), 1, b"fixture")

class SourceHygieneTests(unittest.TestCase):
    def test_candidate_has_only_reviewed_stdlib_imports_and_no_dynamic_execution(self):
        allowed = {"__future__", "ast", "bisect", "contextlib", "dataclasses", "enum",
                   "hashlib", "hmac", "json", "math", "pathlib", "re", "sqlite3",
                   "threading", "typing", "wave", "physics_autopilot"}
        blocked = {"eval", "exec", "compile", "__import__", "exec_module"}
        paths = list((ROOT / "physics_autopilot").rglob("*.py"))
        self.assertGreaterEqual(len(paths), 15)
        for path in paths:
            self.assertFalse(path.is_symlink())
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        extra = {"os", "stat", "secrets"} if path.name == "artifacts.py" and path.parent.name == "core" else set()
                        if path == ROOT / "physics_autopilot/science/formula.py":
                            extra |= {"sympy", "pint"}
                        if path == ROOT / "physics_autopilot/media/kokoro.py":
                            extra |= {"torch", "numpy", "kokoro"}
                        self.assertIn(alias.name.split(".")[0], allowed | extra, str(path))
                if isinstance(node, ast.ImportFrom) and node.level == 0:
                    self.assertIn((node.module or "").split(".")[0], allowed, str(path))
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name):
                        name = node.func.id
                        self.assertNotIn(name, blocked, str(path))
                    elif isinstance(node.func, ast.Attribute):
                        # re.compile is an ordinary regex operation, not Python code execution.
                        name = node.func.attr
                        if name == "compile" and isinstance(node.func.value, ast.Name) and node.func.value.id == "re":
                            continue
                        self.assertNotIn(name, blocked, str(path))

if __name__ == "__main__":
    unittest.main()
