from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from app.config import settings
from app.domain import DriftEvent
from app.service import DriftFrameworkService


class ProcessRequest(BaseModel):
    event: dict[str, Any]
    approved: bool = False


class ProcessResponse(BaseModel):
    audit_id: int
    event: dict[str, Any]
    policy: dict[str, Any]
    risk: dict[str, Any]
    remediation: dict[str, Any]


app = FastAPI(
    title="Terraform Security Drift Framework",
    version="0.1.0",
    description="Policy-driven drift detection and guarded remediation API.",
)

service = DriftFrameworkService(
    policy_path=settings.policy_path,
    database_path=settings.database_path,
    dry_run=settings.dry_run,
    auto_remediate_max_score=settings.auto_remediate_max_score,
)


@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "dry_run": settings.dry_run,
        "environment": settings.app_env,
    }


@app.post("/events/process", response_model=ProcessResponse)
def process_event(request: ProcessRequest) -> dict[str, Any]:
    try:
        event = DriftEvent.from_dict(request.event)
        return service.process(event, approved=request.approved)
    except (TypeError, ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/audit")
def list_audit(limit: int = Query(default=100, ge=1, le=1000)) -> list[dict[str, Any]]:
    return service.audit_store.list_events(limit=limit)


@app.get("/metrics")
def metrics() -> dict[str, Any]:
    return service.audit_store.metrics()
