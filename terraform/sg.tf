data "aws_vpc" "default" {}

resource "aws_security_group" "ec2" {
  name        = "iiw-cpc-photoalbum-ec2"
  description = "Allow TLS inbound traffic and all outbound traffic"
  vpc_id      = data.aws_vpc.default.id
}

resource "aws_vpc_security_group_egress_rule" "allow_all_traffic_ipv4" {
  security_group_id = aws_security_group.ec2.id
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "-1" # semantically equivalent to all ports
}

resource "aws_vpc_security_group_ingress_rule" "allow_http" {
  security_group_id = aws_security_group.ec2.id
  cidr_ipv4         = "0.0.0.0/0"
  from_port         = var.listen_port
  to_port           = var.listen_port
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_ingress_rule" "allow_ssh" {
  security_group_id = aws_security_group.ec2.id
  cidr_ipv4         = "0.0.0.0/0"
  from_port         = 22
  to_port           = 22
  ip_protocol       = "tcp"
}

resource "aws_security_group" "rds" {
  name        = "iiw-cpc-photoalbum-rds"
  description = "Allow database access from VPC"
  vpc_id      = data.aws_vpc.default.id
}

#resource "aws_vpc_security_group_egress_rule" "allow_all_traffic_ipv4_to_vpc" {
#  security_group_id = aws_security_group.rds.id
#  cidr_ipv4         = data.aws_vpc.default.cidr_block
#  ip_protocol       = "-1" # semantically equivalent to all ports
#}

resource "aws_vpc_security_group_ingress_rule" "allow_mysql" {
  security_group_id            = aws_security_group.rds.id
  referenced_security_group_id = aws_security_group.ec2.id
  from_port                    = 3306
  to_port                      = 3306
  ip_protocol                  = "tcp"
}