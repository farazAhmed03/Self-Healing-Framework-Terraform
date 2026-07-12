from __future__ import annotations

import unittest
from pathlib import Path

from app.domain import DriftEvent, Severity
from app.policy_engine import PolicyEngine


ROOT = Path(__file__).resolve().parents[1]


class PolicyEngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = PolicyEngine(ROOT / "policies" / "security_policies.json")

    def test_public_ssh_matches_expected_policy(self) -> None:
        event = DriftEvent(
            drift_type="security_group_public_ssh",
            resource_id="sg-test",
            resource_type="aws_security_group",
            before={},
            after={"public_exposure": True},
        )
        result = self.engine.evaluate(event)
        self.assertTrue(result.matched)
        self.assertEqual(result.policy_id, "SG-001")
        self.assertEqual(result.severity, Severity.HIGH)

    def test_unknown_drift_does_not_match(self) -> None:
        event = DriftEvent(
            drift_type="unknown",
            resource_id="x",
            resource_type="unknown",
            before={},
            after={},
        )
        result = self.engine.evaluate(event)
        self.assertFalse(result.matched)


if __name__ == "__main__":
    unittest.main()
