variable "aws_region" {
  description = "AWS region for the isolated FYP sandbox."
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Environment label."
  type        = string
  default     = "fyp-sandbox"
}

variable "bucket_name" {
  description = "Globally unique S3 bucket name."
  type        = string

  validation {
    condition     = length(var.bucket_name) >= 3 && length(var.bucket_name) <= 63
    error_message = "bucket_name must contain between 3 and 63 characters."
  }
}

variable "vpc_id" {
  description = "VPC ID. Null uses the account's default VPC."
  type        = string
  default     = null
  nullable    = true
}

variable "trusted_admin_cidr" {
  description = "Trusted CIDR allowed to reach SSH. Keep private or your own /32."
  type        = string
  default     = "10.0.0.0/24"

  validation {
    condition     = var.trusted_admin_cidr != "0.0.0.0/0"
    error_message = "Public SSH access is prohibited."
  }
}

variable "enable_cloudtrail" {
  description = "Enable optional CloudTrail resources after reviewing AWS costs."
  type        = bool
  default     = false
}
