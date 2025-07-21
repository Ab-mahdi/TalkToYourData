# Get the latest Amazon Linux 2023 AMI ID from parameter store
data "aws_ssm_parameter" "al2023" {
  name = "/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64"
}

data "aws_vpc" "default" {
  default = true
}

data "aws_subnets" "default" {
  filter {
    name   = "vpc-id"
    values = [data.aws_vpc.default.id]
  }
}

# Security group for instances
resource "aws_security_group" "instance" {
  name   = "webserver-${terraform.workspace}"
  vpc_id = data.aws_vpc.default.id

  tags = {
    Name = "webserver-sg-${terraform.workspace}"
  }
}

# Allow all outbound traffic
resource "aws_security_group_rule" "egress" {
  security_group_id = aws_security_group.instance.id
  type              = "egress"
  protocol          = "-1"
  from_port         = 0
  to_port           = 0
  cidr_blocks       = ["0.0.0.0/0"]
  description       = "allow all outbound traffic (${terraform.workspace})"
}

# Allow incoming SSH from anywhere
resource "aws_security_group_rule" "ssh" {
  security_group_id = aws_security_group.instance.id
  type              = "ingress"
  protocol          = "tcp"
  from_port         = 22
  to_port           = 22
  cidr_blocks       = ["0.0.0.0/0"]
  description       = "allow SSH connections from anywhere (${terraform.workspace})"
}

# Allow the load balancer HTTP access to instances
resource "aws_security_group_rule" "http" {
  security_group_id        = aws_security_group.instance.id
  type                     = "ingress"
  protocol                 = "tcp"
  from_port                = var.listen_port
  to_port                  = var.listen_port
  source_security_group_id = aws_security_group.alb_sg.id
  description              = "allow HTTP from ALB (${terraform.workspace})"
}

# Autoscaling group launch template with security group
resource "aws_launch_template" "launch_template_571571" {
  name_prefix            = "launch_template_571571"
  image_id               = data.aws_ssm_parameter.al2023.value
  instance_type          = var.instance_type
  user_data              = filebase64("userdata.sh")
  vpc_security_group_ids = [aws_security_group.instance.id]

  tags = {
    Name = "launch-template-${terraform.workspace}"
  }
}

# Autoscaling group
resource "aws_autoscaling_group" "autoscaling_571571" {
  max_size            = var.instance_count
  min_size            = var.instance_count
  desired_capacity    = var.instance_count
  vpc_zone_identifier = data.aws_subnets.default.ids
  launch_template {
    id      = aws_launch_template.launch_template_571571.id
    version = "$Latest"
  }
  target_group_arns = [aws_lb_target_group.photo_tg.arn]
}
