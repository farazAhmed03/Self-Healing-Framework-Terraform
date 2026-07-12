# Experimental evaluation plan

## Research questions

- **RQ1:** How accurately does the framework distinguish security drift from
  unsupported or operational drift?
- **RQ2:** How much does event-driven detection reduce mean time to detect
  compared with scheduled Terraform refresh?
- **RQ3:** What proportion of supported drift can be safely remediated without
  human intervention?
- **RQ4:** How effectively do safety gates block destructive or high-blast-radius
  remediation?
- **RQ5:** How much does the framework reduce mean time to remediation compared
  with a manual Terraform workflow?

## Dataset design

Use 10 drift scenarios, 3 environment variants, and 5 repetitions:

```text
10 scenarios x 3 variants x 5 repetitions = 150 runs
```

Include at least 20 negative/benign events to measure false positives.

## Independent variables

- Detection mode: scheduled refresh vs CloudTrail/EventBridge trigger
- Drift category
- Number of affected resources
- Terraform action: update vs replace/delete
- Approval status

## Dependent variables

- Detection precision, recall, F1
- Mean time to detect
- Mean time to remediate
- Remediation success rate
- Unsafe remediation rate
- Approval rate
- Verification success rate
- Rollback success rate

## Baselines

1. Terraform `plan -refresh-only` alone
2. AWS Config notification alone
3. Static IaC scan alone
4. Proposed integrated framework

## Required evidence

- Raw event JSON
- Terraform plan JSON
- Policy decision
- Risk score and reasons
- Approval evidence
- Apply output
- Post-remediation refresh plan
- Timing measurements
- Final compliance status
