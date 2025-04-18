import os
from flask import Flask, render_template, url_for, request, redirect, jsonify
from sqlalchemy import create_engine, text, MetaData, Table, Column, Sequence, Integer, String, select, delete, insert
from mimetypes import guess_extension
from uuid import uuid4
import boto3
import logging

# Konfiguration
S3_BUCKET_NAME = "piciiw2025"  # ← Dein S3-Bucket
AWS_REGION = "us-east-1"       # Oder passe an deine tatsächliche Region an

# S3-Client initialisieren
s3 = boto3.client("s3", region_name=AWS_REGION)

# Flask App
app = Flask(__name__)

# SQLite DB
engine = create_engine("sqlite:///data.db")
meta = MetaData()

# Tabelle definieren (mit extend_existing für wiederholte Ausführung)
try:
    photos = Table("photos", meta,
        Column("id", Integer, Sequence("id_seq", start=1), primary_key=True),
        Column("title", String(50)),
        Column("photo_filename", String(255)),
        extend_existing=True
    )
    meta.create_all(engine)
except Exception as e:
    logging.error(f"Error creating table: {e}")
    photos = Table("photos", meta, autoload_with=engine, extend_existing=True)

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
    photo_filename = None
    if 'photo' in request.files and request.files['photo']:
        file = request.files['photo']
        ext = guess_extension(file.mimetype) or ".jpg"
        filename = f"photo_{str(uuid4())}{ext}"

        try:
            s3.upload_fileobj(
                Fileobj=file,
                Bucket=S3_BUCKET_NAME,
                Key=filename,
                ExtraArgs={"ContentType": file.mimetype}
            )
            photo_filename = f"https://{S3_BUCKET_NAME}.s3.{AWS_REGION}.amazonaws.com/{filename}"
            logging.info(f"File uploaded successfully: {photo_filename}")
        except Exception as e:
            logging.error(f"Error uploading file: {e}")
            return jsonify({"error": "Upload failed", "details": str(e)}), 500

    # In Datenbank speichern
    with engine.connect() as conn:
        conn.execute(insert(photos).values(
            {
                'title': request.form['title'],
                'photo_filename': photo_filename
            }
        ))
        conn.commit()

    # JSON-Antwort zurückgeben
    return jsonify({"message": "Bild erfolgreich hochgeladen", "url": photo_filename}), 200

if __name__ == "__main__":
    app.run(debug=True)
