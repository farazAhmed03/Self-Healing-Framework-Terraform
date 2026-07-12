from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4


class Severity(str, Enum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Decision(str, Enum):
    IGNORE = "ignore"
    NOTIFY = "notify"
    AUTO_REMEDIATE = "auto_remediate"
    REQUIRE_APPROVAL = "require_approval"
    BLOCK = "block"


@dataclass(slots=True)
class DriftEvent:
    drift_type: str
    resource_id: str
    resource_type: str
    before: dict[str, Any]
    after: dict[str, Any]
    source: str = "simulation"
    actor: str = "unknown"
    account_id: str = "sandbox"
    region: str = "us-east-1"
    terraform_actions: list[str] = field(default_factory=lambda: ["update"])
    metadata: dict[str, Any] = field(default_factory=dict)
    event_id: str = field(default_factory=lambda: str(uuid4()))
    occurred_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "DriftEvent":
        known = {
            "drift_type",
            "resource_id",
            "resource_type",
            "before",
            "after",
            "source",
            "actor",
            "account_id",
            "region",
            "terraform_actions",
            "metadata",
            "event_id",
            "occurred_at",
        }
        clean = {k: v for k, v in value.items() if k in known}
        return cls(**clean)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class PolicyResult:
    matched: bool
    policy_id: str = "NONE"
    title: str = "No matching security policy"
    severity: Severity = Severity.INFO
    base_score: int = 0
    remediation_template: str | None = None
    requires_approval: bool = False
    explanation: str = "The drift was not classified as a supported security issue."

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["severity"] = self.severity.value
        return result


@dataclass(slots=True)
class RiskResult:
    score: int
    reasons: list[str]
    destructive: bool
    blast_radius: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class RemediationResult:
    decision: Decision
    status: str
    commands: list[str]
    message: str
    dry_run: bool
    verification_status: str = "not_run"

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["decision"] = self.decision.value
        return result
