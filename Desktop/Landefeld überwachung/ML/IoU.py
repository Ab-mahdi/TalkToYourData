import cv2
import numpy as np
from sklearn.metrics import precision_recall_fscore_support

# Funktion zur Berechnung des IoU
def calculate_iou(box1, box2):
    x1, y1, w1, h1 = box1
    x2, y2, w2, h2 = box2

    # Berechne die Koordinaten der Schnittmenge
    xA = max(x1, x2)
    yA = max(y1, y2)
    xB = min(x1 + w1, x2 + w2)
    yB = min(y1 + h1, y2 + h2)

    # Berechne die Fläche der Schnittmenge und der Vereinigungsfläche
    intersection_area = max(0, xB - xA) * max(0, yB - yA)
    box1_area = w1 * h1
    box2_area = w2 * h2
    union_area = box1_area + box2_area - intersection_area

    # Berechne IoU
    iou = intersection_area / union_area
    return iou

# YOLO-Konfiguration und -Gewichte
yolo_net = cv2.dnn.readNet("yolov5.weights", "yolov5.cfg")
layer_names = yolo_net.getLayerNames()
output_layers = [layer_names[i - 1] for i in yolo_net.getUnconnectedOutLayers()]

# Initialisiere die Webcam
cap = cv2.VideoCapture(0)  # Oder verwende ein Video: cap = cv2.VideoCapture("video.mp4")

# Variablen für Metriken
threshold = 0.5
landefeld_box = [100, 100, 200, 200]  # Beispielkoordinaten für das Landefeld (Ground Truth)
predicted_drones = []
true_positive = 0
false_positive = 0
false_negative = 0

while True:
    # Hole ein Frame von der Webcam
    ret, frame = cap.read()
    if not ret:
        break

    # Erkennung der Landefeld-Bounding-Box mit OpenCV (hier ein Beispiel mit einem einfachen Rechteck)
    # Normalerweise würdest du hier deine OpenCV-Erkennung einfügen
    landefeld_box = [100, 100, 200, 200]  # Beispiel: Landefeld in (x, y, Breite, Höhe)
    cv2.rectangle(frame, (landefeld_box[0], landefeld_box[1]),
                  (landefeld_box[0] + landefeld_box[2], landefeld_box[1] + landefeld_box[3]),
                  (0, 0, 255), 2)  # Zeichne das Landefeld (rote Box)

    # Bereite das Bild für YOLO vor
    blob = cv2.dnn.blobFromImage(frame, 0.00392, (416, 416), (0, 0, 0), True, crop=False)
    yolo_net.setInput(blob)
    detections = yolo_net.forward(output_layers)
    
    # Gehe durch alle erkannten Objekte und erhalte die Drohne
    detected_drones = []
    for detection in detections:
        for obj in detection:
            scores = obj[5:]
            class_id = np.argmax(scores)
            confidence = scores[class_id]
            
            # Wenn die Drohne mit einer hohen Wahrscheinlichkeit erkannt wird
            if confidence > threshold and class_id == 0:  # Angenommen, '0' ist der ID für die Drohne
                center_x = int(obj[0] * frame.shape[1])
                center_y = int(obj[1] * frame.shape[0])
                w = int(obj[2] * frame.shape[1])
                h = int(obj[3] * frame.shape[0])

                # Berechne die Bounding Box der Drohne
                drone_box = [center_x - w // 2, center_y - h // 2, w, h]
                detected_drones.append(drone_box)

                # Zeichne die Bounding Box der Drohne
                cv2.rectangle(frame, (drone_box[0], drone_box[1]),
                              (drone_box[0] + drone_box[2], drone_box[1] + drone_box[3]),
                              (0, 255, 0), 2)  # Zeichne die Drohne (grüne Box)

                # Berechne den IoU zwischen Landefeld und Drohne
                iou = calculate_iou(landefeld_box, drone_box)

                # Wenn der IoU hoch genug ist, wird es als True Positive gezählt
                if iou > 0.5:
                    true_positive += 1
                else:
                    false_positive += 1

    # Vergleiche die Drohnen, die erkannt wurden, mit den erwarteten Drohnen
    if len(detected_drones) == 0:
        false_negative += 1

    # Berechne Precision, Recall und F1-Score
    precision, recall, f1_score, _ = precision_recall_fscore_support(
        [1] * true_positive + [0] * false_positive + [1] * false_negative,
        [1] * true_positive + [1] * false_positive + [0] * false_negative,
        average="binary"
    )

    # Ausgabe der finalen Metriken für den Schwellenwert
    print(f"Ergebnisse für Schwellenwert {threshold}:")
    print(f"Präzision: {precision:.2f}, Recall: {recall:.2f}, F1-Score: {f1_score:.2f}\n")

    # Zeige das Ergebnis an
    cv2.imshow("Testing", frame)

    # Drücke 'q', um das Testen zu beenden
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
