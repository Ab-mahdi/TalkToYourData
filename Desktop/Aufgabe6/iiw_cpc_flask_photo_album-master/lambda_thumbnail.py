import os
import pymysql
import boto3
from PIL import Image
from io import BytesIO

def lambda_handler(event, context):
    # S3 Event Infos
    s3_event = event['Records'][0]['s3']
    bucket = s3_event['bucket']['name']
    key = s3_event['object']['key']

    # Endlosschleife verhindern: Nur Originale verarbeiten
    if key.endswith('.small.jpg') or key.endswith('.small.jpeg'):
        return {'status': 'skipped thumbnail'}

    # S3 Client
    s3 = boto3.client('s3')
    # Bild aus S3 laden
    obj = s3.get_object(Bucket=bucket, Key=key)
    img_data = obj['Body'].read()
    img = Image.open(BytesIO(img_data))
    # Thumbnail erzeugen
    img.thumbnail((100, 100))
    thumb_buffer = BytesIO()
    img.save(thumb_buffer, format='JPEG')
    thumb_buffer.seek(0)
    # Thumbnail-Name
    if key.lower().endswith('.jpeg'):
        thumb_key = key[:-5] + '.small.jpeg'
    elif key.lower().endswith('.jpg'):
        thumb_key = key[:-4] + '.small.jpg'
    else:
        thumb_key = key + '.small.jpg'
    # Thumbnail nach S3 hochladen
    s3.put_object(Bucket=bucket, Key=thumb_key, Body=thumb_buffer, ContentType='image/jpeg', ACL='private')
    # DB-Verbindung
    conn = pymysql.connect(
        host=os.environ['DB_HOST'],
        user=os.environ['DB_USERNAME'],
        password=os.environ['DB_PASSWORD'],
        database=os.environ['DB_NAME'],
        port=int(os.environ.get('DB_PORT', 3306)),
        cursorclass=pymysql.cursors.DictCursor
    )
    # Thumbnail-URL bauen (wie im Flask)
    region = os.environ.get('AWS_REGION')
    thumb_url = f"https://{bucket}.s3.{region}.amazonaws.com/{thumb_key}"
    # Datenbank aktualisieren
    with conn.cursor() as cursor:
        sql = "UPDATE photos SET thumbnail_filename=%s WHERE photo_filename=%s"
        cursor.execute(sql, (thumb_url, f"https://{bucket}.s3.{region}.amazonaws.com/{key}"))
        conn.commit()
    conn.close()
    return {'status': 'thumbnail created', 'thumbnail': thumb_url} 