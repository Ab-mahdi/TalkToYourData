import cv2
import torch
import pathlib
import numpy as np
from sklearn.metrics import precision_recall_fscore_support

# Fix für PosixPath-Problem auf Windows
temp = pathlib.PosixPath
pathlib.PosixPath = pathlib.WindowsPath

# YOLOv5-Modell laden1
MODEL_PATH = "C:/Users/Mahdi/Desktop/ML/best.pt"  # Pfad zur .pt-Datei
model = torch.hub.load('ultralytics/yolov5', 'custom', path=MODEL_PATH, force_reload=True)

# Drohnen-Stream-URL
drone_stream_url = "http://root:Mahdi123@169.254.225.89/mjpg/video.mjpg"
cap = cv2.VideoCapture(drone_stream_url)

# Überprüfen, ob der Stream geöffnet wurde
if not cap.isOpened():
    print("Fehler: Stream konnte nicht geöffnet werden.")
    exit()

# Variablen für Metriken
threshold = 0.5
landefeld_box = [100, 100, 200, 200]  # Beispielhafte Koordinaten für das Landefeld
true_positive = 0
false_positive = 0
false_negative = 0
frame_count = 0

# Funktion zur Berechnung des IoU (Intersection over Union)
def calculate_iou(box1, box2):
    x1, y1, w1, h1 = box1
    x2, y2, w2, h2 = box2
    xA = max(x1, x2)
    yA = max(y1, y2)
    xB = min(x1 + w1, x2 + w2)
    yB = min(y1 + h1, y2 + h2)
    intersection_area = max(0, xB - xA) * max(0, yB - yA)
    union_area = w1 * h1 + w2 * h2 - intersection_area
    return intersection_area / union_area if union_area != 0 else 0

# Funktion zur Berechnung der Metriken
def compute_metrics(tp, fp, fn):
    precision, recall, f1_score, _ = precision_recall_fscore_support(
        [1] * tp + [0] * fp + [1] * fn,
        [1] * tp + [1] * fp + [0] * fn,
        average="binary"
    )
    return precision, recall, f1_score

while True:
    ret, frame = cap.read()
    if not ret:
        print("Fehler: Frame konnte nicht gelesen werden.")
        break

    # Bildvorverarbeitung
    frame = cv2.GaussianBlur(frame, (5, 5), 0)

    if frame_count % 5 == 0:
        # YOLOv5-Inferenz auf dem Frame durchführen
        results = model(frame)
        detected_drones = []

        for obj in results.xyxy[0]:  # xyxy enthält die erkannten Objekte
            x1, y1, x2, y2, conf, cls = obj.tolist()
            if conf > threshold and int(cls) == 0:  # 0 ist die Klassen-ID für eine Drohne
                drone_box = [int(x1), int(y1), int(x2 - x1), int(y2 - y1)]
                detected_drones.append(drone_box)
                
                iou = calculate_iou(landefeld_box, drone_box)
                if iou > 0.5:
                    true_positive += 1
                else:
                    false_positive += 1

        if len(detected_drones) == 0:
            false_negative += 1
        
        precision, recall, f1_score = compute_metrics(true_positive, false_positive, false_negative)
        print(f"Präzision: {precision:.2f}, Recall: {recall:.2f}, F1-Score: {f1_score:.2f}")

    # Ergebnisse auf dem Frame rendern
    rendered_frame = results.render()[0]
    cv2.imshow("Drone Object Detection", rendered_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

    frame_count += 1

cap.release()
cv2.destroyAllWindows()
