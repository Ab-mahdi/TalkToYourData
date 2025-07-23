#!/bin/bash
# Docker und AWS CLI installieren
apt-get update
apt-get install -y docker.io awscli

# ECR Login (ersetze REGION und ACCOUNT_ID durch Terraform-Variablen oder Platzhalter)
REGION="eu-central-1"
ACCOUNT_ID="<AWS_ACCOUNT_ID>"
REPO_URL="${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com/photo-album:latest"

$(aws ecr get-login-password --region $REGION | docker login --username AWS --password-stdin ${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com)

docker pull $REPO_URL

docker run -d -p 8000:8000 --restart always $REPO_URL
