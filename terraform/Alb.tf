############################
#  Application Load Balancer
############################


data "aws_subnets" "public" {
  filter {
    name   = "vpc-id"
    values = [data.aws_vpc.default.id]
  }
}

resource "aws_security_group" "alb_sg" {
  name   = "alb-${terraform.workspace}-sg"
  vpc_id = data.aws_vpc.default.id

  tags = {
    Name = "alb-sg-${terraform.workspace}"
  }
}

# Port 80 rein
resource "aws_security_group_rule" "alb_http_in" {
  security_group_id = aws_security_group.alb_sg.id
  type              = "ingress"
  protocol          = "tcp"
  from_port         = var.http_port
  to_port           = var.http_port
  cidr_blocks       = ["0.0.0.0/0"]
  description       = "allow HTTP from anywhere (${terraform.workspace})"
}

# Alles raus
resource "aws_security_group_rule" "alb_all_out" {
  security_group_id = aws_security_group.alb_sg.id
  type              = "egress"
  protocol          = "-1"
  from_port         = 0
  to_port           = 0
  cidr_blocks       = ["0.0.0.0/0"]
  description       = "allow all outbound traffic (${terraform.workspace})"
}

resource "aws_lb" "photo_alb" {
  name               = "photo-${terraform.workspace}-alb"
  load_balancer_type = "application"
  security_groups    = [aws_security_group.alb_sg.id]
  subnets            = data.aws_subnets.public.ids

  tags = {
    Name = "photo-alb-${terraform.workspace}"
  }
}

#########################
#  Target Group auf 8080
#########################
resource "aws_lb_target_group" "photo_tg" {
  name     = "photo-${terraform.workspace}-tg"
  port     = var.listen_port # 8080!
  protocol = "HTTP"
  vpc_id   = data.aws_vpc.default.id

  health_check {
    path                = "/"
    port                = "traffic-port"
    healthy_threshold   = 2
    unhealthy_threshold = 2
    timeout             = 5
    interval            = 30
  }

  tags = {
    Name = "photo-tg-${terraform.workspace}"
  }
}

################
#  Listener 80
################
resource "aws_lb_listener" "photo_http_listener" {
  load_balancer_arn = aws_lb.photo_alb.arn
  port              = var.http_port # 80
  protocol          = "HTTP"

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.photo_tg.arn
  }
}