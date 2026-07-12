# Terraform sandbox

This baseline intentionally deploys only a small set of resources.

## Prerequisites

- Terraform 1.6+
- AWS CLI configured for an isolated student sandbox
- A globally unique S3 bucket name
- A non-public trusted administration CIDR

## Commands

```bash
cp terraform.tfvars.example terraform.tfvars
terraform init
terraform fmt -check
terraform validate
terraform plan
terraform apply
```

Destroy the sandbox after experiments:

```bash
terraform destroy
```

Never commit `terraform.tfvars`, state files, credentials, or saved plans.
