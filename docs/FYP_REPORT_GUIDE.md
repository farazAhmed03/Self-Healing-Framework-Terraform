# FYP report guide

## Chapter 1 — Introduction

- Cloud configuration drift problem
- Terraform desired state versus live AWS state
- Security impact of public access, disabled logging, and excessive IAM
- Motivation for safe self-healing
- Objectives, scope, contributions, and limitations

## Chapter 2 — Literature review

Organize literature into:

1. Infrastructure as Code security smells
2. Terraform static analysis
3. Runtime configuration drift
4. Policy as Code
5. Cloud auto-remediation
6. Safety, rollback, and human-in-the-loop control

End with a gap table showing that detection, risk-aware remediation, verification,
and rollback are rarely evaluated as one reproducible closed loop.

## Chapter 3 — Methodology

- Design-science research method
- Threat model
- Architecture
- Drift taxonomy
- Policy definition process
- Risk formula
- Approval thresholds
- Experiment design and baselines

## Chapter 4 — Implementation

Explain each repository component, API, database schema, Terraform baseline,
security policies, simulation mode, and AWS integration.

## Chapter 5 — Results

Report confusion matrix, timing, success rate, unsafe-remediation rate, and
per-scenario analysis. Include failures, not only successful screenshots.

## Chapter 6 — Discussion

- Why some drift is safe to auto-remediate
- Why IAM and resource replacement need approval
- Validity threats
- Cost and scalability
- Generalization limits

## Chapter 7 — Conclusion and future work

Future work can add ML/LLM assistance, multi-account support, policy mining,
confidence calibration, and formal verification.
