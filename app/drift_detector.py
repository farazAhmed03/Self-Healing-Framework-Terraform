from __future__ import annotations

from typing import Any

from app.domain import DriftEvent


class TerraformPlanDriftDetector:
    """Converts Terraform plan JSON resource changes into normalized drift events."""

    def detect(self, plan_json: dict[str, Any]) -> list[DriftEvent]:
        events: list[DriftEvent] = []
        for change_item in plan_json.get("resource_changes", []):
            change = change_item.get("change", {})
            actions = change.get("actions", [])
            if not actions or actions == ["no-op"]:
                continue

            address = change_item.get("address", "unknown")
            resource_type = change_item.get("type", "unknown")
            drift_type = self._infer_drift_type(resource_type, change)
            events.append(
                DriftEvent(
                    drift_type=drift_type,
                    resource_id=address,
                    resource_type=resource_type,
                    before=change.get("before") or {},
                    after=change.get("after") or {},
                    source="terraform_plan",
                    terraform_actions=self._normalize_actions(actions),
                    metadata={
                        "affected_resources": 1,
                        "change_reason": change_item.get("action_reason"),
                    },
                )
            )
        return events

    @staticmethod
    def _normalize_actions(actions: list[str]) -> list[str]:
        if actions == ["delete", "create"]:
            return ["replace"]
        if actions == ["create", "delete"]:
            return ["replace"]
        return actions

    @staticmethod
    def _infer_drift_type(resource_type: str, change: dict[str, Any]) -> str:
        before = change.get("before") or {}
        after = change.get("after") or {}

        if resource_type == "aws_s3_bucket_public_access_block":
            if before.get("block_public_acls") is False and after.get("block_public_acls") is True:
                return "s3_public_access_block_disabled"
        if resource_type == "aws_cloudtrail":
            if before.get("enable_logging") is False and after.get("enable_logging") is True:
                return "cloudtrail_logging_stopped"
        if resource_type == "aws_security_group":
            return "security_group_changed"
        if resource_type.startswith("aws_iam"):
            return "iam_policy_changed"
        return f"generic_{resource_type}_drift"
