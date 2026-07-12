from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # Core simulation and tests still work without python-dotenv.
    def load_dotenv() -> None:
        return None


load_dotenv()


def _as_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True, slots=True)
class Settings:
    app_env: str = os.getenv("APP_ENV", "development")
    dry_run: bool = _as_bool(os.getenv("DRY_RUN"), True)
    auto_remediate_max_score: int = int(os.getenv("AUTO_REMEDIATE_MAX_SCORE", "85"))
    database_path: Path = Path(os.getenv("DATABASE_PATH", "./data/audit.db"))
    policy_path: Path = Path(
        os.getenv("POLICY_PATH", "./policies/security_policies.json")
    )
    terraform_dir: Path = Path(os.getenv("TERRAFORM_DIR", "./terraform"))
    terraform_timeout_seconds: int = int(
        os.getenv("TERRAFORM_TIMEOUT_SECONDS", "120")
    )
    enable_real_aws_drift: bool = _as_bool(
        os.getenv("ENABLE_REAL_AWS_DRIFT"), False
    )
    aws_region: str = os.getenv("AWS_REGION", "us-east-1")


settings = Settings()
