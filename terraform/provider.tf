provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "terraform-security-drift-fyp"
      ManagedBy   = "Terraform"
      Environment = var.environment
    }
  }
}
