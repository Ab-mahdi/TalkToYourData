variable "ami_id" {
  description = "AMI for launch template"
}

variable "instance_type" {
  description = "EC2 type"
  default     = "t3.micro"
}

variable "instance_count" {
  description = "ASG size"
  default     = 1
}

variable "http_port" {
  description = "Public port"
  default     = 80
}

variable "listen_port" {
  description = "App port"
  default     = 8000
}

# App / DB / S3
variable "bucket_name" {}
variable "db_name" {
  default = "photo_album"
}
variable "git_repo_url" {}
