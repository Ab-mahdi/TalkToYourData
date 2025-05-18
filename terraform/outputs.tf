output "photo_album_url" {
  value = "http://${aws_instance.default.public_dns}:${var.listen_port}"
}