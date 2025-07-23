# Terraform Setup für Lambda Thumbnail Generator

## Voraussetzungen
- AWS CLI konfiguriert
- Terraform installiert
- Lambda ZIP (mit Abhängigkeiten) gebaut und im Projektverzeichnis vorhanden (`lambda_thumbnail.zip`)

## Variablen
Die wichtigsten Variablen werden in `variables.tf` definiert und müssen beim Ausführen gesetzt werden, z.B. per `terraform.tfvars` oder als CLI-Parameter:

```
aws_region     = "eu-central-1"
s3_bucket      = "mein-foto-bucket"
s3_bucket_arn  = "arn:aws:s3:::mein-foto-bucket"
db_host        = "..."
db_username    = "..."
db_password    = "..."
db_name        = "..."
```

## Deployment
1. Abhängigkeiten für Lambda lokal installieren und ZIP bauen:
   ```
   pip install -r requirements.txt -t lambda_build/
   cp lambda_thumbnail.py lambda_build/
   cd lambda_build
   zip -r ../lambda_thumbnail.zip .
   cd ..
   ```
2. In das Terraform-Verzeichnis wechseln:
   ```
   cd terraform
   terraform init
   terraform apply
   ```

## Hinweise
- Die Lambda benötigt Netzwerkzugriff auf die Datenbank (z.B. RDS Security Group anpassen).
- Die S3-Event-Notification triggert die Lambda nur für neue JPG-Uploads mit Prefix `photo_`.
- Die Lambda prüft selbst, ob es sich um ein Originalbild handelt, um Endlosschleifen zu vermeiden. 

## VPC & Security Groups
- Trage deine VPC-ID und mindestens zwei Subnet-IDs in die `terraform.tfvars` ein:
  ```hcl
  vpc_id     = "vpc-..."
  subnet_ids = ["subnet-...", "subnet-..."]
  rds_security_group_id = "sg-..."
  ```
- Die Lambda wird automatisch in die VPC eingebunden und bekommt eine eigene Security Group.
- Die RDS-Security Group wird so angepasst, dass die Lambda auf Port 3306 zugreifen darf. 