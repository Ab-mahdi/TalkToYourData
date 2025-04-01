import cv2
import torch
import pathlib

# Fix für PosixPath-Problem auf Windows
temp = pathlib.PosixPath
pathlib.PosixPath = pathlib.WindowsPath

# Pfad zu Ihrem trainierten YOLOv5-Modell
MODEL_PATH = "C:/Users/Mahdi/Desktop/ML/best.pt"  # Pfad zur .pt-Datei

# YOLOv5-Modell laden
model = torch.hub.load('ultralytics/yolov5', 'custom', path=MODEL_PATH, force_reload=True)

# Kamera-Stream der Drohne initialisieren
DRONE_STREAM_URL = "http://root:Mahdi123@169.254.169.170/mjpg/video.mjpg"  # Stream-URL der Drohne
cap = cv2.VideoCapture(DRONE_STREAM_URL)

# Überprüfen, ob der Stream geöffnet wurde
if not cap.isOpened():
    print("Fehler: Stream konnte nicht geöffnet werden.")
    exit()

# Echtzeit-Objekterkennung
while True:
    # Frame aus dem Stream lesen
    ret, frame = cap.read()
    if not ret:
        print("Fehler: Frame konnte nicht gelesen werden.")
        break

    # YOLOv5-Inferenz auf dem Frame durchführen
    results = model(frame)

    # Ergebnisse rendern (Bounding Boxes, Labels, Konfidenzen)
    rendered_frame = results.render()[0]  # Rendert die erkannten Objekte auf dem Frame

    # Frame anzeigen
    cv2.imshow("Drone Object Detection", rendered_frame)

    # Beenden bei Drücken der 'q'-Taste
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Ressourcen freigeben
cap.release()
cv2.destroyAllWindows()