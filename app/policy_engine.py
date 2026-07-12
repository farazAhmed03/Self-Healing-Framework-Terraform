from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.domain import DriftEvent, PolicyResult, Severity


class PolicyConfigurationError(RuntimeError):
    pass


class PolicyEngine:
    def __init__(self, policy_path: Path):
        self.policy_path = policy_path
        self.policies = self._load()

    def _load(self) -> list[dict[str, Any]]:
        try:
            payload = json.loads(self.policy_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise PolicyConfigurationError(
                f"Could not load policies from {self.policy_path}: {exc}"
            ) from exc

        policies = payload.get("policies")
        if not isinstance(policies, list):
            raise PolicyConfigurationError("Policy file must contain a 'policies' list.")
        return policies

    def evaluate(self, event: DriftEvent) -> PolicyResult:
        for policy in self.policies:
            if self._matches(policy.get("match", {}), event):
                return PolicyResult(
                    matched=True,
                    policy_id=policy["id"],
                    title=policy["title"],
                    severity=Severity(policy["severity"]),
                    base_score=int(policy["base_score"]),
                    remediation_template=policy.get("remediation_template"),
                    requires_approval=bool(policy.get("requires_approval", False)),
                    explanation=policy["explanation"],
                )
        return PolicyResult(matched=False)

    @staticmethod
    def _matches(match: dict[str, Any], event: DriftEvent) -> bool:
        event_data = event.to_dict()
        for key, expected in match.items():
            actual = PolicyEngine._resolve(event_data, key)
            if isinstance(expected, list):
                if actual not in expected:
                    return False
            elif actual != expected:
                return False
        return True

    @staticmethod
    def _resolve(data: dict[str, Any], dotted_key: str) -> Any:
        current: Any = data
        for part in dotted_key.split("."):
            if not isinstance(current, dict) or part not in current:
                return None
            current = current[part]
        return current
