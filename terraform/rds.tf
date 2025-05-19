resource "aws_db_instance" "default" {
  allocated_storage           = 10
  identifier                  = "iiw-cpc-photoalbum"
  db_name                     = var.db_name
  engine                      = "mariadb"
  engine_version              = "11.4.5"
  instance_class              = "db.t4g.micro"
  manage_master_user_password = true
  username                    = "admin"
  vpc_security_group_ids      = [aws_security_group.rds.id]
  skip_final_snapshot         = true
}
