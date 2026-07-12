from __future__ import annotations

import unittest

from app.domain import Decision, DriftEvent, PolicyResult, RiskResult, Severity
from app.remediation_engine import RemediationEngine


class RemediationEngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = RemediationEngine(dry_run=True, auto_remediate_max_score=69)

    def test_safe_known_drift_generates_dry_run_plan(self) -> None:
        event = DriftEvent(
            drift_type="s3_encryption_removed",
            resource_id="bucket",
            resource_type="aws_s3_bucket",
            before={},
            after={},
        )
        policy = PolicyResult(
            matched=True,
            policy_id="S3-002",
            title="Encryption removed",
            severity=Severity.HIGH,
            base_score=50,
            remediation_template="restore_s3_encryption",
        )
        risk = RiskResult(score=58, reasons=[], destructive=False, blast_radius=1)
        result = self.engine.decide(event, policy, risk)
        self.assertEqual(result.decision, Decision.AUTO_REMEDIATE)
        self.assertEqual(result.status, "planned_dry_run")

    def test_iam_policy_requires_approval(self) -> None:
        event = DriftEvent(
            drift_type="iam_administrator_access_attached",
            resource_id="role",
            resource_type="aws_iam_role_policy_attachment",
            before={},
            after={},
        )
        policy = PolicyResult(
            matched=True,
            policy_id="IAM-001",
            title="Admin attached",
            severity=Severity.CRITICAL,
            base_score=75,
            remediation_template="review_iam_policy",
            requires_approval=True,
        )
        risk = RiskResult(score=95, reasons=[], destructive=False, blast_radius=1)
        result = self.engine.decide(event, policy, risk)
        self.assertEqual(result.decision, Decision.REQUIRE_APPROVAL)

    def test_destructive_action_never_auto_applies(self) -> None:
        event = DriftEvent(
            drift_type="ebs_encryption_disabled",
            resource_id="vol",
            resource_type="aws_ebs_volume",
            before={},
            after={},
            terraform_actions=["replace"],
        )
        policy = PolicyResult(
            matched=True,
            policy_id="EBS-001",
            title="EBS",
            severity=Severity.HIGH,
            base_score=58,
            remediation_template="review_ebs_replacement",
        )
        risk = RiskResult(score=100, reasons=[], destructive=True, blast_radius=1)
        result = self.engine.decide(event, policy, risk, approved=True)
        self.assertEqual(result.status, "blocked_destructive_change")


if __name__ == "__main__":
    unittest.main()
