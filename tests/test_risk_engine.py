from __future__ import annotations

import unittest

from app.domain import DriftEvent, PolicyResult, Severity
from app.risk_engine import RiskEngine


class RiskEngineTests(unittest.TestCase):
    def test_destructive_action_increases_score_and_blocks_flag(self) -> None:
        event = DriftEvent(
            drift_type="ebs_encryption_disabled",
            resource_id="vol-test",
            resource_type="aws_ebs_volume",
            before={"encrypted": True},
            after={"encrypted": False},
            terraform_actions=["replace"],
            metadata={"affected_resources": 2},
        )
        policy = PolicyResult(
            matched=True,
            policy_id="EBS-001",
            title="EBS encryption disabled",
            severity=Severity.HIGH,
            base_score=58,
        )
        result = RiskEngine().calculate(event, policy)
        self.assertTrue(result.destructive)
        self.assertGreaterEqual(result.score, 90)
        self.assertEqual(result.blast_radius, 2)


if __name__ == "__main__":
    unittest.main()
