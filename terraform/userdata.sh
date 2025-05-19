#!/bin/sh

# Install required software

dnf install -y git python3.12 python3.12-pip

# Clone application repo

rm -rf /app
mkdir -p /app
git clone ${git_repo_url} /app

# Create venv and install required modules

cd /app
python3.12 -mvenv .
source bin/activate
pip install -r requirements.txt

# Create config for app

cat <<EOF > /app/.env
BUCKET_NAME=${bucket_name}
DB_NAME=${db_name}
DB_HOST=${db_host}
DB_PASSWORD_SECRET_ARN=${db_password_secret_arn}
EOF

# Create systemd unit

cat <<EOF > /etc/systemd/system/photo-album.service
[Unit]
Description=Photoalbum web application
After=network.target

[Service]
User=root
WorkingDirectory=/app
ExecStart=/app/bin/gunicorn -b 0.0.0.0:${listen_port} -w 4 app:app
Restart=always

[Install]
WantedBy=multi-user.target
EOF

systemctl enable photo-album
systemctl start photo-album
