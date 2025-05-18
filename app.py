import os
from dotenv import load_dotenv
import boto3
from flask import Flask, render_template, url_for, request, redirect
from sqlalchemy import create_engine, text, MetaData, Table, Column, Sequence, Integer, String, select, delete, insert
from mimetypes import guess_extension
from uuid import uuid4
import json

load_dotenv()

from botocore.config import Config
my_config = Config(
    region_name = os.environ.get("AWS_REGION", "us-east-1")
)

s3_client = boto3.client('s3', config=my_config)
BUCKET_NAME = os.environ.get('BUCKET_NAME', 'default-bucket-name')

secrets_client = boto3.client('secretsmanager', config=my_config)
db_credentials = json.loads(secrets_client.get_secret_value(SecretId=os.environ.get("DB_PASSWORD_SECRET_ID"))["SecretString"])

## initialize database
app = Flask(__name__)
engine = create_engine(f"mysql+pymysql://{db_credentials['username']}:{db_credentials['password']}@{os.environ.get('DB_HOST')}/{os.environ.get('DB_NAME')}?charset=utf8mb4")

meta = MetaData()
meta.reflect(engine)
try:
    photos = Table("photos", meta,
        Column("id", Integer, Sequence("id_seq", start=1), primary_key=True),
        Column("title", String(50)),
        Column("photo_filename", String(255))
    )
    meta.create_all(engine)
except:
    photos = Table("photos", meta, autoload_with=engine)

@app.route("/")
def homepage():
    with engine.connect() as conn:
        result = conn.execute(select(photos))
    return render_template("index.html", photos=result, base_url=f"http://{BUCKET_NAME}.s3-website-us-east-1.amazonaws.com", delete_url=url_for("delete_photo"), insert_url=url_for("insert_photo"))

@app.route("/delete")
def delete_photo():
    with engine.connect() as conn:
        res = conn.execute(select(photos).where(photos.c.id == request.args.get('id'))).first()
        s3_client.delete_object(Bucket=BUCKET_NAME, Key=res.photo_filename)
        conn.execute(delete(photos).where(photos.c.id == request.args.get('id')))
        conn.commit()
    return redirect(url_for("homepage"))

@app.route("/insert", methods=["POST"])
def insert_photo():
    photo_filename = None
    if request.files['photo']:
        ext = guess_extension(request.files['photo'].mimetype)
        photo_filename = f"photo_{str(uuid4())}{ext}"
        try:
            s3_client.upload_fileobj(request.files['photo'].stream, BUCKET_NAME, photo_filename)
        except Exception as e:
            print(f"Upload failed: {e}")

    with engine.connect() as conn:
        newid = conn.execute(insert(photos).values(
            {
                    'title': request.form['title'],
                    'photo_filename': photo_filename
            }
        )).inserted_primary_key[0]
        conn.commit()
    
    return redirect(url_for("homepage"))