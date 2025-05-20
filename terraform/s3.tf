resource "random_string" "random" {
  length           = 8
  special = false
}

resource "aws_s3_bucket" "default" {
  bucket        = "${var.bucket_name}-${lower(random_string.random.result)}"
  force_destroy = true
}

resource "aws_s3_bucket_website_configuration" "default" {
  bucket = aws_s3_bucket.default.id

  index_document {
    suffix = "index.html"
  }
}

data "aws_iam_policy_document" "allow_public_get_object" {
  statement {
    principals {
      type        = "*"
      identifiers = ["*"]
    }

    actions = [
      "s3:GetObject"
    ]

    resources = [
      "${aws_s3_bucket.default.arn}/*"
    ]
  }
}

resource "aws_s3_bucket_policy" "default" {
  bucket = aws_s3_bucket.default.id
  policy = data.aws_iam_policy_document.allow_public_get_object.json
}

resource "aws_s3_bucket_public_access_block" "default" {
  bucket = aws_s3_bucket.default.id

  block_public_acls       = false
  block_public_policy     = false
  ignore_public_acls      = false
  restrict_public_buckets = false
}
