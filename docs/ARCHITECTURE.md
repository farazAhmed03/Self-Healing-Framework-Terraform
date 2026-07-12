# Architecture specification

## Components

1. **AWS event collector** receives EventBridge-wrapped CloudTrail events.
2. **Terraform drift detector** parses `terraform show -json` output.
3. **Normalizer** converts provider-specific data to a common `DriftEvent`.
4. **Policy engine** maps supported security drift to deterministic policies.
5. **Risk engine** calculates a score using severity, resource criticality,
   public exposure, destructive actions, and blast radius.
6. **Safety gate** selects auto-remediation, approval, notification, or blocking.
7. **Remediation planner** uses allow-listed Terraform workflows only.
8. **Verifier** confirms a clean refresh plan and policy compliance.
9. **Audit store** records immutable-style event evidence for the prototype.
10. **Dashboard/API** expose evidence and decisions to the administrator.

## Trust boundaries

- Terraform configuration is the desired-state authority.
- Live AWS is untrusted input and may contain accidental or malicious drift.
- CloudTrail supplies actor context but is not treated as the sole drift oracle.
- User-supplied event JSON is validated but must not become a shell command.
- Remediation templates are allow-listed in source code.
- Saved Terraform plans must be externally reviewed before non-dry-run execution.

## State machine

```text
DETECTED
  -> CLASSIFIED
  -> RISK_SCORED
  -> PLANNED
  -> [PENDING_APPROVAL | BLOCKED | DRY_RUN_READY]
  -> APPLIED
  -> VERIFIED
  -> [CLOSED | ROLLBACK_REQUIRED | ESCALATED]
```
