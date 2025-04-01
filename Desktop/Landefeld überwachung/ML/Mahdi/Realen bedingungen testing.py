import cv2
import torch
import numpy as np
from sklearn.metrics import precision_recall_fscore_support

# YOLOv5 Modell laden
model = torch.hub.load('ultralytics/yolov5', 'custom', path='best.pt', force_reload=True)

# Videodatei einlesen
VIDEO_PATH = "test_video.mp4"
cap = cv2.VideoCapture(VIDEO_PATH)

# Ground-Truth Bounding Box für das Landefeld (manuell gesetzt)
landefeld_box = [100, 100, 200, 200]  # Beispielkoordinaten [x, y, width, height]

# Variablen für Metrik-Berechnung
true_positive = 0
false_positive = 0
false_negative = 0
frame_count = 0
threshold = 0.5  # Mindest-IoU für eine korrekte Erkennung

# IoU-Funktion
def calculate_iou(box1, box2):
    x1, y1, w1, h1 = box1
    x2, y2, w2, h2 = box2

    xA = max(x1, x2)
    yA = max(y1, y2)
    xB = min(x1 + w1, x2 + w2)
    yB = min(y1 + h1, y2 + h2)

    intersection_area = max(0, xB - xA) * max(0, yB - yA)
    box1_area = w1 * h1
    box2_area = w2 * h2
    union_area = box1_area + box2_area - intersection_area

    return intersection_area / union_area if union_area != 0 else 0

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame_count += 1

    # YOLO-Vorhersage nur alle 5 Frames
    if frame_count % 5 == 0:
        results = model(frame)  # YOLO-Inferenz
        detected_drones = []

        for detection in results.xywh[0]:  # YOLO gibt (x, y, w, h, confidence, class) zurück
            x, y, w, h, conf, cls = detection.tolist()

            # Wenn die Drohne erkannt wurde (Klasse 0 = Drohne)
            if int(cls) == 0 and conf > 0.5:
                drone_box = [int(x), int(y), int(w), int(h)]
                detected_drones.append(drone_box)

                # IoU berechnen zwischen Drohne und Landefeld
                iou = calculate_iou(landefeld_box, drone_box)

                if iou > threshold:
                    true_positive += 1
                else:
                    false_positive += 1

        # Wenn keine Drohne erkannt wurde, aber eine erwartet wurde
        if len(detected_drones) == 0:
            false_negative += 1

        # Precision, Recall, F1-Score berechnen
        precision, recall, f1_score, _ = precision_recall_fscore_support(
            [1] * true_positive + [0] * false_positive + [1] * false_negative,
            [1] * true_positive + [1] * false_positive + [0] * false_negative,
            average="binary"
        )

        print(f"Frame {frame_count}: Precision={precision:.2f}, Recall={recall:.2f}, F1-Score={f1_score:.2f}")

    # Video anzeigen
    cv2.imshow("Frame", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
