# Output for the Load Balancer DNS name
output "alb_public_dns_names" {
  value = aws_lb.photo_alb.dns_name
}

# Output for the Auto Scaling Group instances' public DNS names
data "aws_instances" "asg_instances" {
  instance_tags = {
    "aws:autoscaling:groupName" = aws_autoscaling_group.autoscaling_571571.name
  }
}

output "ec2_instance_public_dns_names" {
  value = data.aws_instances.asg_instances.public_ips
}

output "ecr_repository_url" {
  value = aws_ecr_repository.photo_album.repository_url
}
