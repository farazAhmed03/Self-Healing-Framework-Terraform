from __future__ import annotations

from app.domain import (
    Decision,
    DriftEvent,
    PolicyResult,
    RemediationResult,
    RiskResult,
)


TEMPLATES: dict[str, list[str]] = {
    "restore_s3_public_access_block": [
        "terraform plan -refresh-only -out=remediation.tfplan",
        "terraform apply remediation.tfplan",
        "terraform plan -refresh-only",
    ],
    "restore_s3_encryption": [
        "terraform plan -refresh-only -out=remediation.tfplan",
        "terraform apply remediation.tfplan",
        "terraform plan -refresh-only",
    ],
    "remove_public_security_group_rule": [
        "terraform plan -refresh-only -out=remediation.tfplan",
        "terraform apply remediation.tfplan",
        "terraform plan -refresh-only",
    ],
    "restart_cloudtrail_logging": [
        "terraform plan -refresh-only -out=remediation.tfplan",
        "terraform apply remediation.tfplan",
        "terraform plan -refresh-only",
    ],
    "restore_cloudtrail_validation": [
        "terraform plan -refresh-only -out=remediation.tfplan",
        "terraform apply remediation.tfplan",
        "terraform plan -refresh-only",
    ],
    "review_iam_policy": [
        "terraform plan -refresh-only -out=remediation.tfplan",
        "human approval required before apply",
    ],
    "review_ebs_replacement": [
        "terraform plan -refresh-only -out=remediation.tfplan",
        "human approval required because encryption may require replacement",
    ],
}


class RemediationEngine:
    def __init__(self, dry_run: bool = True, auto_remediate_max_score: int = 69):
        self.dry_run = dry_run
        self.auto_remediate_max_score = auto_remediate_max_score

    def decide(
        self,
        event: DriftEvent,
        policy: PolicyResult,
        risk: RiskResult,
        approved: bool = False,
    ) -> RemediationResult:
        if not policy.matched:
            return RemediationResult(
                decision=Decision.NOTIFY,
                status="unsupported_drift",
                commands=[],
                message="No allow-listed remediation policy matched this drift.",
                dry_run=self.dry_run,
            )

        commands = TEMPLATES.get(policy.remediation_template or "", [])
        if not commands:
            return RemediationResult(
                decision=Decision.BLOCK,
                status="missing_template",
                commands=[],
                message="Policy matched but no remediation template is available.",
                dry_run=self.dry_run,
            )

        if risk.destructive:
            return RemediationResult(
                decision=Decision.REQUIRE_APPROVAL,
                status="blocked_destructive_change",
                commands=commands,
                message="Delete/replace action detected. Automatic apply is blocked.",
                dry_run=self.dry_run,
            )

        approval_required = (
            policy.requires_approval or risk.score > self.auto_remediate_max_score
        )
        if approval_required and not approved:
            return RemediationResult(
                decision=Decision.REQUIRE_APPROVAL,
                status="pending_approval",
                commands=commands,
                message="Risk or policy threshold requires human approval.",
                dry_run=self.dry_run,
            )

        if self.dry_run:
            return RemediationResult(
                decision=Decision.AUTO_REMEDIATE,
                status="planned_dry_run",
                commands=commands,
                message="Safe remediation plan generated; no real change was applied.",
                dry_run=True,
                verification_status="simulated_pass",
            )

        # A production adapter should execute a pre-saved, reviewed Terraform plan.
        # This prototype intentionally does not shell-execute arbitrary commands here.
        return RemediationResult(
            decision=Decision.AUTO_REMEDIATE,
            status="ready_for_executor",
            commands=commands,
            message=(
                "Safety checks passed. Hand off the saved plan to TerraformRunner "
                "after external authorization."
            ),
            dry_run=False,
            verification_status="pending",
        )
