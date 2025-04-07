import os

from flask import Flask, render_template, url_for, request, redirect
from sqlalchemy import create_engine, text, MetaData, Table, Column, Sequence, Integer, String, select, delete, insert
from mimetypes import guess_extension
from uuid import uuid4

STATIC_DIRECTORY = "static"

## create static folder
if not os.path.isdir(STATIC_DIRECTORY):
    os.mkdir(STATIC_DIRECTORY)

## initialize database
app = Flask(__name__)
engine = create_engine("sqlite:///data.db")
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
    if request.files['photo']:
        ext = guess_extension(request.files['photo'].mimetype)
        photo_filename = os.path.join(STATIC_DIRECTORY, f"photo_{str(uuid4())}{ext}")
        request.files['photo'].save(photo_filename)

    with engine.connect() as conn:
        newid = conn.execute(insert(photos).values(
            {
                    'title': request.form['title'],
                    'photo_filename': photo_filename
            }
        )).inserted_primary_key[0]
        conn.commit()
    
    return redirect(url_for("homepage"))