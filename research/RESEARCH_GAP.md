# Proposed research gap

Existing Infrastructure-as-Code security work often focuses on static
misconfiguration detection, while cloud-native remediation systems commonly use
provider-specific trigger/action rules. There is room for a reproducible,
Terraform-centered framework that combines:

- runtime event evidence,
- desired-versus-actual state confirmation,
- security-specific policy classification,
- risk and blast-radius scoring,
- guarded remediation,
- human approval for dangerous changes,
- post-remediation verification, and
- experimentally measured safety.

## Proposed contribution statement

This project designs and evaluates a policy-aware, closed-loop security drift
framework for Terraform-managed AWS infrastructure. The framework combines
CloudTrail/EventBridge evidence with Terraform state reconciliation, applies
deterministic security policies, blocks destructive remediation, and records
verifiable outcomes for controlled drift experiments.
