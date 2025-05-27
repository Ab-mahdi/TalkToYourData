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


data "aws_subnets" "default" {
  filter {
    name   = "vpc-id"
    values = [data.aws_vpc.default.id]
  }
}

data "aws_subnet" "default" {
  count =length(data.aws_subnets.default.ids)
  id = data.aws_subnets.default.ids[count.index]
}

locals {
  public_subnet_ids = [for x in data.aws_subnet.default : x.id if x.map_public_ip_on_launch]
  ## In der Uebung hatten wir es so gemacht:
  # [for x in data.aws_subnet.default : x.id if try(x.tags.Name, "default") == "default"]
}

resource "aws_instance" "default" {
  ami                    = var.ami_id
  instance_type          = var.ec2_instance_type
  iam_instance_profile   = "LabInstanceProfile"
  key_name               = "vockey"
  subnet_id              = local.public_subnet_ids[0]

  user_data              = templatefile("userdata.sh", local.user_data_params)
  vpc_security_group_ids = [aws_security_group.ec2.id]
  tags = {
    Name = "iiw-cpc-photoalbum"
  }
}
#
