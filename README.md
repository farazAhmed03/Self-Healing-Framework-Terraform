# Policy-Driven Self-Healing Terraform Security Drift Framework for AWS

A FYP-grade, safety-first prototype for detecting security-relevant drift between
Terraform-managed desired state and live AWS infrastructure, classifying risk,
and safely remediating approved cases.

## What is included

- Terraform secure baseline for AWS S3, Security Groups, IAM, and optional CloudTrail
- Policy-as-code security classification (10 sample policies)
- Risk scoring and blast-radius checks
- Automatic remediation planning with approval gates
- Dry-run by default
- FastAPI REST backend
- Streamlit dashboard
- SQLite audit trail
- CloudTrail event normalization
- Terraform plan JSON parser
- 10 reproducible simulated drift scenarios
- Optional, explicitly gated real-AWS drift injector
- Unit tests, CI workflow, experiment plan, threat model, and FYP report guide

## Safety model

The system never performs a real remediation unless all of the following are true:

1. `DRY_RUN=false`
2. the drift matches an allow-listed remediation template
3. the Terraform plan contains no delete or replace action
4. the risk score is below the configured threshold
5. any required human approval has been recorded

Real AWS drift injection is separately gated by both:

- `ENABLE_REAL_AWS_DRIFT=true`
- the CLI flag `--confirm`

Use only in an isolated student sandbox account.

## Quick start: simulation mode

Requirements: Python 3.11+

```bash
python -m venv .venv
source .venv/bin/activate              # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env

python scripts/run_demo.py
python -m unittest discover -s tests -v
```

Start the API:

```bash
uvicorn app.api:app --reload
```

Open API docs at `http://127.0.0.1:8000/docs`.

Start the dashboard in another terminal:

```bash
streamlit run dashboard.py
```

## Terraform sandbox deployment

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
# Edit bucket_name and region
terraform init
terraform fmt -check
terraform validate
terraform plan
terraform apply
```

CloudTrail is disabled by default because it may create usage charges. Enable it only
after reviewing the AWS pricing and your student sandbox limits.

## Demo sequence for the FYP panel

1. Deploy the secure Terraform baseline.
2. Start the API and dashboard.
3. Run a simulated public-SSH drift event.
4. Show policy violation, risk score, actor, and proposed remediation.
5. Show that low-risk/non-destructive remediation is eligible for automation.
6. Run an unauthorized IAM admin-policy event.
7. Show that the framework blocks automatic remediation and requests approval.
8. Display the audit trail and experiment metrics.
9. In an isolated AWS sandbox, repeat one scenario using CloudTrail/EventBridge.
10. Run `terraform plan -refresh-only` to confirm the repaired state.

## Architecture

```mermaid
flowchart LR
    A[Terraform desired state] --> D[Drift detector]
    B[AWS live state] --> D
    C[CloudTrail/EventBridge] --> D
    D --> P[Policy engine]
    P --> R[Risk and blast-radius engine]
    R --> G{Safety gate}
    G -->|safe| M[Remediation planner/executor]
    G -->|risky| H[Human approval]
    H --> M
    M --> V[Post-remediation verification]
    V --> L[SQLite audit log and dashboard]
    V -->|failed| X[Rollback or escalation]
```

## Project structure

```text
app/                  Core Python application
data/                 Reproducible sample drift events
docs/                 Architecture, threat model, experiment and report guides
policies/             Security policy definitions
scripts/              Demo and controlled drift tools
terraform/            Secure AWS baseline
tests/                 Unit tests
research/              Literature and research-gap notes
```

## Supported sample drift scenarios

| ID | Scenario | Default response |
|---|---|---|
| SG-001 | SSH open to 0.0.0.0/0 | auto-remediation candidate |
| SG-002 | RDP open to 0.0.0.0/0 | auto-remediation candidate |
| SG-003 | Database port publicly exposed | approval may be required |
| S3-001 | Public Access Block disabled | auto-remediation candidate |
| S3-002 | S3 encryption removed | auto-remediation candidate |
| CT-001 | CloudTrail logging stopped | auto-remediation candidate |
| CT-002 | Log-file validation disabled | remediation candidate |
| IAM-001 | AdministratorAccess attached | mandatory approval |
| IAM-002 | Wildcard IAM action added | mandatory approval |
| EBS-001 | EBS encryption disabled | approval/replacement check |

## Important limitation

This repository is a complete academic prototype and runnable starter, not a
production-ready security product. Real AWS deployment, EventBridge wiring,
organization-wide IAM design, disaster recovery, and cloud billing controls must
be adapted to your own account and university requirements.
