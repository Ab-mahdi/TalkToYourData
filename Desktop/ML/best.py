import cv2
import torch
import pathlib

# Fix für PosixPath-Problem auf Windows
temp = pathlib.PosixPath
pathlib.PosixPath = pathlib.WindowsPath

# Minimale Konfiguration für die Kamera
CONFIG = {
    "camera": {
        "stream_url": "http://169.254.46.204/mjpg/video.mjpg",
        "credentials": {"username": "root", "password": "1234567"},
        "resolution": (640, 480)
    }
}

# Pfad zu deinem trainierten YOLOv5-Modell
MODEL_PATH = "C:/Users/Mahdi/Desktop/ML/best.pt"

# YOLOv5-Modell laden
print("[INFO] Lade YOLOv5-Modell...")
model = torch.hub.load('ultralytics/yolov5', 'custom', path=MODEL_PATH, force_reload=True)

# Kamera-Stream initialisieren
stream_url = CONFIG["camera"]["stream_url"]
username = CONFIG["camera"]["credentials"]["username"]
password = CONFIG["camera"]["credentials"]["password"]

# Authentifizierung in die URL einfügen
auth_stream_url = f"http://{username}:{password}@{stream_url.split('//')[1]}"

cap = cv2.VideoCapture(auth_stream_url)

if not cap.isOpened():
    print("[ERROR] Fehler: Stream konnte nicht geöffnet werden.")
    exit()

# Echtzeit-Objekterkennung
while True:
    ret, frame = cap.read()
    if not ret:
        print("[ERROR] Fehler: Frame konnte nicht gelesen werden.")
        break

    # YOLOv5-Inferenz auf dem Frame durchführen
    results = model(frame)

    # Ergebnisse rendern (Bounding Boxes, Labels, Konfidenzen)
    rendered_frame = results.render()[0]

    # Frame anzeigen
    cv2.imshow("Drone Object Detection", rendered_frame)

    # Beenden bei Drücken der 'q'-Taste
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Ressourcen freigeben
cap.release()
cv2.destroyAllWindows()
