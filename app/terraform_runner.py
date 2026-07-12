from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any


class TerraformExecutionError(RuntimeError):
    pass


class TerraformRunner:
    def __init__(self, terraform_dir: Path, timeout_seconds: int = 120):
        self.terraform_dir = terraform_dir.resolve()
        self.timeout_seconds = timeout_seconds

    def _run(self, command: list[str]) -> subprocess.CompletedProcess[str]:
        if not self.terraform_dir.exists():
            raise TerraformExecutionError(
                f"Terraform directory does not exist: {self.terraform_dir}"
            )
        try:
            return subprocess.run(
                command,
                cwd=self.terraform_dir,
                text=True,
                capture_output=True,
                check=False,
                timeout=self.timeout_seconds,
            )
        except FileNotFoundError as exc:
            raise TerraformExecutionError(
                "Terraform executable was not found on PATH."
            ) from exc
        except subprocess.TimeoutExpired as exc:
            raise TerraformExecutionError(
                f"Terraform command timed out after {self.timeout_seconds} seconds."
            ) from exc

    def validate(self) -> dict[str, Any]:
        result = self._run(["terraform", "validate", "-json"])
        try:
            payload = json.loads(result.stdout or "{}")
        except json.JSONDecodeError:
            payload = {"valid": False, "diagnostics": [], "raw": result.stdout}
        payload["returncode"] = result.returncode
        payload["stderr"] = result.stderr
        return payload

    def refresh_plan(self, plan_name: str = "drift.tfplan") -> dict[str, Any]:
        plan_path = self.terraform_dir / plan_name
        plan_result = self._run(
            ["terraform", "plan", "-refresh-only", "-out", str(plan_path)]
        )
        if plan_result.returncode not in {0, 2}:
            raise TerraformExecutionError(plan_result.stderr or plan_result.stdout)

        show_result = self._run(["terraform", "show", "-json", str(plan_path)])
        if show_result.returncode != 0:
            raise TerraformExecutionError(show_result.stderr or show_result.stdout)
        return json.loads(show_result.stdout)

    def apply_saved_plan(self, plan_name: str) -> dict[str, Any]:
        if "/" in plan_name or "\\" in plan_name or ".." in plan_name:
            raise TerraformExecutionError("Unsafe plan filename.")
        plan_path = self.terraform_dir / plan_name
        if not plan_path.exists():
            raise TerraformExecutionError(f"Saved plan not found: {plan_name}")
        result = self._run(["terraform", "apply", "-auto-approve", str(plan_path)])
        return {
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
