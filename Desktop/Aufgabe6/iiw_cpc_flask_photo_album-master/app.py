import os

from flask import Flask, render_template, url_for, request, redirect
from sqlalchemy import URL, create_engine, text, MetaData, Table, Column, Sequence, Integer, String, select, delete, insert
from mimetypes import guess_extension
from uuid import uuid4
import boto3
from botocore.exceptions import NoCredentialsError
from dotenv import load_dotenv
from sqlalchemy.exc import OperationalError

load_dotenv()

# Konfiguration
AWS_BUCKET_NAME = os.environ.get("AWS_BUCKET_NAME")
AWS_REGION = os.environ.get("AWS_REGION")

# MariaDB Konfiguration
DATABASE = {
    'drivername': 'mysql+pymysql',
    'username': os.environ.get("DB_USERNAME"),
    'password': os.environ.get("DB_PASSWORD"),
    'host': os.environ.get("DB_HOST"),
    'port': os.environ.get("DB_PORT"),
    'database':  os.environ.get("DB_NAME")
}

## initialize database
app = Flask(__name__)
engine = create_engine(URL.create(**DATABASE))
meta = MetaData()
meta.reflect(engine)
try:
    photos = Table("photos", meta,
        Column("id", Integer, Sequence("id_seq", start=1), primary_key=True),
        Column("title", String(50)),
        Column("photo_filename", String(255)),
        Column("thumbnail_filename", String(255), nullable=True)  # NEU: Thumbnail-Spalte
    )
    meta.create_all(engine)
except:
    photos = Table("photos", meta, autoload_with=engine)

# AWS S3 Client
s3 = boto3.client("s3", region_name=AWS_REGION)

def upload_to_s3(file_obj, filename, content_type):
    try:
        s3.upload_fileobj(
            Fileobj=file_obj,
            Bucket=AWS_BUCKET_NAME,
            Key=filename,
            ExtraArgs={"ContentType": content_type, "ACL": "private"}
        )
        url = f"https://{AWS_BUCKET_NAME}.s3.{AWS_REGION}.amazonaws.com/{filename}"
        return url
    except NoCredentialsError:
        print(" AWS Credentials not found.")
        return None
@app.route("/")
def homepage():
    with engine.connect() as conn:
        result = conn.execute(select(photos))
    return render_template("index.html", photos=result, delete_url=url_for("delete_person"), insert_url=url_for("insert_person"))

@app.route("/delete")
def delete_person():
    with engine.connect() as conn:
        conn.execute(delete(photos).where(photos.c.id == request.args.get('id')))
        conn.commit()
    return redirect(url_for("homepage"))

@app.route("/insert", methods=["POST"])
def insert_person():
    photo_url = None
    if request.files['photo']:
        file = request.files['photo']
        ext = guess_extension(file.mimetype) or ".jpg"
        filename = f"photo_{uuid4()}{ext}"
        photo_url = upload_to_s3(file, filename, file.mimetype)

    with engine.connect() as conn:
        conn.execute(insert(photos).values(
            {
                'title': request.form['title'],
                'photo_filename': photo_url,
                'thumbnail_filename': None  # Thumbnail ist beim Upload noch nicht vorhanden
            }
        ))
        conn.commit()
    
    return redirect(url_for("homepage"))
