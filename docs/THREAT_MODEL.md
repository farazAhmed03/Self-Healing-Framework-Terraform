# Threat model

## Assets

- Terraform configuration and state
- AWS resources and credentials
- Security policies
- Audit records
- Saved Terraform plans
- Approval decisions

## Adversaries and failure modes

- Accidental console/API changes
- Compromised AWS credentials
- Malicious IAM privilege escalation
- Tampered Terraform configuration
- Poisoned or incomplete event data
- Race conditions between detection and apply
- Excessive remediation blast radius
- Failed or partial Terraform apply
- Stolen approval token
- Audit-log modification

## Controls implemented in the prototype

- Dry-run is the default
- Explicit allow-list of remediation templates
- Delete/replace detection
- Risk threshold and mandatory approvals
- No direct execution of event-provided commands
- Terraform plan filename validation
- SQLite audit evidence
- Real drift injection requires two explicit gates
- Unit tests for supported policy and safety decisions

## Controls required for production extension

- Remote encrypted Terraform state with locking
- Signed commits and protected branches
- AWS Organizations and SCPs
- MFA-backed approval
- KMS-encrypted audit storage with retention lock
- Event deduplication and idempotency keys
- Distributed lock before apply
- Canary/sandbox apply
- Automatic rollback plans
- CloudWatch alarms and incident integration
