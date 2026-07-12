from __future__ import annotations

from typing import Any

from app.domain import DriftEvent


EVENT_MAP = {
    "AuthorizeSecurityGroupIngress": (
        "security_group_changed",
        "aws_security_group",
    ),
    "DeletePublicAccessBlock": (
        "s3_public_access_block_disabled",
        "aws_s3_bucket_public_access_block",
    ),
    "PutBucketPolicy": (
        "s3_bucket_policy_changed",
        "aws_s3_bucket_policy",
    ),
    "StopLogging": (
        "cloudtrail_logging_stopped",
        "aws_cloudtrail",
    ),
    "AttachRolePolicy": (
        "iam_managed_policy_attached",
        "aws_iam_role_policy_attachment",
    ),
}


class CloudTrailEventParser:
    def parse(self, eventbridge_event: dict[str, Any]) -> DriftEvent | None:
        detail = eventbridge_event.get("detail", {})
        event_name = detail.get("eventName")
        if event_name not in EVENT_MAP:
            return None

        drift_type, resource_type = EVENT_MAP[event_name]
        request = detail.get("requestParameters") or {}
        identity = detail.get("userIdentity") or {}
        resource_id = self._resource_id(event_name, request)

        return DriftEvent(
            drift_type=drift_type,
            resource_id=resource_id,
            resource_type=resource_type,
            before={},
            after={
                "request_parameters": request,
                "public_exposure": self._is_public_exposure(request),
            },
            source="cloudtrail",
            actor=identity.get("arn") or identity.get("principalId") or "unknown",
            account_id=detail.get("recipientAccountId", "unknown"),
            region=detail.get("awsRegion", "unknown"),
            terraform_actions=["update"],
            metadata={
                "event_name": event_name,
                "source_ip": detail.get("sourceIPAddress"),
                "affected_resources": 1,
            },
            occurred_at=detail.get("eventTime") or eventbridge_event.get("time"),
        )

    @staticmethod
    def _resource_id(event_name: str, request: dict[str, Any]) -> str:
        keys = {
            "AuthorizeSecurityGroupIngress": "groupId",
            "DeletePublicAccessBlock": "bucketName",
            "PutBucketPolicy": "bucketName",
            "StopLogging": "name",
            "AttachRolePolicy": "roleName",
        }
        return str(request.get(keys[event_name], "unknown"))

    @staticmethod
    def _is_public_exposure(request: dict[str, Any]) -> bool:
        serialized = str(request)
        return "0.0.0.0/0" in serialized or "::/0" in serialized
