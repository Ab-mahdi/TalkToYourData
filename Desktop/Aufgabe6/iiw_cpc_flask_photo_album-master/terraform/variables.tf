variable "aws_region" {
  description = "AWS Region"
  type        = string
}

variable "s3_bucket" {
  description = "S3 Bucket Name"
  type        = string
}

variable "s3_bucket_arn" {
  description = "S3 Bucket ARN"
  type        = string
}

variable "db_host" {
  description = "DB Hostname"
  type        = string
}

variable "db_username" {
  description = "DB Username"
  type        = string
}

variable "db_password" {
  description = "DB Password"
  type        = string
  sensitive   = true
}

variable "db_name" {
  description = "DB Name"
  type        = string
}

variable "vpc_id" {
  description = "VPC ID"
  type        = string
}

variable "subnet_ids" {
  description = "List of Subnet IDs for Lambda"
  type        = list(string)
}

variable "rds_security_group_id" {
  description = "Security Group ID of the RDS database"
  type        = string
} 