from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.config import settings  # noqa: E402
from app.domain import DriftEvent  # noqa: E402
from app.service import DriftFrameworkService  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Process one drift event JSON file.")
    parser.add_argument("event_file", type=Path)
    parser.add_argument("--approved", action="store_true")
    args = parser.parse_args()

    raw = json.loads(args.event_file.read_text(encoding="utf-8"))
    service = DriftFrameworkService(
        policy_path=settings.policy_path,
        database_path=settings.database_path,
        dry_run=settings.dry_run,
        auto_remediate_max_score=settings.auto_remediate_max_score,
    )
    result = service.process(DriftEvent.from_dict(raw), approved=args.approved)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
