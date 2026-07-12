from __future__ import annotations

from app.domain import DriftEvent, PolicyResult, RiskResult


CRITICAL_RESOURCE_WEIGHTS = {
    "aws_iam_role_policy": 20,
    "aws_iam_role_policy_attachment": 20,
    "aws_iam_policy": 20,
    "aws_cloudtrail": 10,
    "aws_security_group": 10,
    "aws_s3_bucket": 8,
    "aws_ebs_volume": 12,
}


class RiskEngine:
    def calculate(self, event: DriftEvent, policy: PolicyResult) -> RiskResult:
        score = policy.base_score
        reasons = [f"Policy base score: {policy.base_score}"]

        resource_weight = CRITICAL_RESOURCE_WEIGHTS.get(event.resource_type, 5)
        score += resource_weight
        reasons.append(
            f"Resource criticality ({event.resource_type}): +{resource_weight}"
        )

        actions = set(event.terraform_actions)
        destructive = bool(actions & {"delete", "replace", "create_delete", "delete_create"})
        if destructive:
            score += 30
            reasons.append("Destructive Terraform action detected: +30")

        blast_radius = int(event.metadata.get("affected_resources", 1))
        blast_penalty = min(max(blast_radius - 1, 0) * 3, 15)
        if blast_penalty:
            score += blast_penalty
            reasons.append(f"Blast radius ({blast_radius} resources): +{blast_penalty}")

        if event.after.get("public_exposure") is True:
            score += 10
            reasons.append("Public exposure is present: +10")

        if event.source == "cloudtrail":
            score += 3
            reasons.append("Runtime AWS control-plane change: +3")

        return RiskResult(
            score=min(score, 100),
            reasons=reasons,
            destructive=destructive,
            blast_radius=blast_radius,
        )
