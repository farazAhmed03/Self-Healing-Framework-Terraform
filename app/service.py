from __future__ import annotations

from pathlib import Path
from typing import Any

from app.audit_store import AuditStore
from app.domain import DriftEvent
from app.policy_engine import PolicyEngine
from app.remediation_engine import RemediationEngine
from app.risk_engine import RiskEngine


class DriftFrameworkService:
    def __init__(
        self,
        policy_path: Path,
        database_path: Path,
        dry_run: bool = True,
        auto_remediate_max_score: int = 69,
    ):
        self.policy_engine = PolicyEngine(policy_path)
        self.risk_engine = RiskEngine()
        self.remediation_engine = RemediationEngine(
            dry_run=dry_run,
            auto_remediate_max_score=auto_remediate_max_score,
        )
        self.audit_store = AuditStore(database_path)

    def process(self, event: DriftEvent, approved: bool = False) -> dict[str, Any]:
        policy = self.policy_engine.evaluate(event)
        risk = self.risk_engine.calculate(event, policy)
        remediation = self.remediation_engine.decide(
            event=event,
            policy=policy,
            risk=risk,
            approved=approved,
        )
        result = {
            "event": event.to_dict(),
            "policy": policy.to_dict(),
            "risk": risk.to_dict(),
            "remediation": remediation.to_dict(),
        }
        audit_id = self.audit_store.record(result)
        result["audit_id"] = audit_id
        return result
