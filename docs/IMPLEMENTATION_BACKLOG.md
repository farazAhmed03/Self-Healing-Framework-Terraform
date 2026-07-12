# Implementation backlog

## Included MVP

- [x] Terraform baseline
- [x] Policy engine
- [x] Risk and blast-radius scoring
- [x] Remediation decision engine
- [x] Approval gate
- [x] Audit storage
- [x] FastAPI endpoints
- [x] Streamlit dashboard
- [x] Simulation dataset
- [x] CloudTrail parser
- [x] Terraform plan parser
- [x] Unit tests
- [x] Safe real-AWS drift injector

## FYP integration tasks

- [ ] Deploy Terraform to your isolated AWS account
- [ ] Create EventBridge rules for selected CloudTrail API events
- [ ] Route EventBridge to Lambda/API endpoint
- [ ] Store Terraform state remotely with locking
- [ ] Add authentication to API/dashboard
- [ ] Implement approval token or GitHub pull request workflow
- [ ] Execute only reviewed saved Terraform plans
- [ ] Add post-apply verification and rollback adapters
- [ ] Run 150 experiments
- [ ] Produce plots and statistical analysis
- [ ] Record final demonstration
