output "secure_bucket_name" {
  value = aws_s3_bucket.secure_data.id
}

output "security_group_id" {
  value = aws_security_group.admin.id
}

output "demo_role_name" {
  value = aws_iam_role.demo_read_only.name
}

output "cloudtrail_name" {
  value = var.enable_cloudtrail ? aws_cloudtrail.security[0].name : null
}
