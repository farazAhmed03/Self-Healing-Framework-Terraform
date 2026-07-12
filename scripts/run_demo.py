from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.domain import DriftEvent  # noqa: E402
from app.service import DriftFrameworkService  # noqa: E402


def main() -> None:
    events_path = PROJECT_ROOT / "data" / "sample_drift_events.json"
    policy_path = PROJECT_ROOT / "policies" / "security_policies.json"
    events = json.loads(events_path.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as temporary_directory:
        service = DriftFrameworkService(
            policy_path=policy_path,
            database_path=Path(temporary_directory) / "demo-audit.db",
            dry_run=True,
            auto_remediate_max_score=85,
        )

        print("=" * 78)
        print("POLICY-DRIVEN TERRAFORM SECURITY DRIFT FRAMEWORK — SIMULATION")
        print("=" * 78)
        for raw_event in events:
            result = service.process(DriftEvent.from_dict(raw_event))
            policy = result["policy"]
            risk = result["risk"]
            remediation = result["remediation"]
            print(
                f"{policy['policy_id']:8} | "
                f"{policy['severity']:8} | "
                f"risk={risk['score']:3} | "
                f"{remediation['decision']:17} | "
                f"{raw_event['resource_id']}"
            )

        print("-" * 78)
        print(json.dumps(service.audit_store.metrics(), indent=2))
        print("\nSimulation complete. No AWS resources were changed.")


if __name__ == "__main__":
    main()
