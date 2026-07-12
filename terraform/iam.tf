data "aws_iam_policy_document" "demo_assume_role" {
  statement {
    effect  = "Allow"
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["ec2.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "demo_read_only" {
  name_prefix        = "fyp-drift-demo-"
  assume_role_policy = data.aws_iam_policy_document.demo_assume_role.json
}

data "aws_iam_policy_document" "demo_read_only" {
  statement {
    sid       = "ReadOwnBucketMetadata"
    effect    = "Allow"
    actions   = ["s3:GetBucketLocation", "s3:ListBucket"]
    resources = [aws_s3_bucket.secure_data.arn]
  }
}

resource "aws_iam_role_policy" "demo_read_only" {
  name_prefix = "fyp-read-only-"
  role        = aws_iam_role.demo_read_only.id
  policy      = data.aws_iam_policy_document.demo_read_only.json
}
