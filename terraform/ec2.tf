locals {
  user_data_params = {
    bucket_name            = aws_s3_bucket.default.id
    db_name                = var.db_name
    db_host                = aws_db_instance.default.endpoint
    db_password_secret_arn = aws_db_instance.default.master_user_secret[0].secret_arn
    git_repo_url           = var.git_repo_url
    listen_port            = var.listen_port
  }
}

resource "aws_instance" "default" {
  ami                    = var.ami_id
  instance_type          = var.ec2_instance_type
  iam_instance_profile   = "LabInstanceProfile"
  key_name               = "vockey"
  user_data              = templatefile("userdata.sh", local.user_data_params)
  vpc_security_group_ids = [aws_security_group.ec2.id]
  tags = {
    Name = "iiw-cpc-photoalbum"
  }
}
