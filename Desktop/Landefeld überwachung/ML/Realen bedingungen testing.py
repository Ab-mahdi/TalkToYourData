import cv2
import torch
import numpy as np
from sklearn.metrics import precision_recall_fscore_support
import pathlib

# Fix für PosixPath-Problem auf Windows
temp = pathlib.PosixPath
pathlib.PosixPath = pathlib.WindowsPath

MODEL_PATH = "C:/Users/Mahdi/Desktop/ML/best.pt"

class DetectionSystem:
    def __init__(self, video_path, detection_config):
        self.landefeld_box = None  # [x1, y1, x2, y2] Format
        self.cap = cv2.VideoCapture(video_path)
        self.true_positive = 0
        self.false_positive = 0
        self.false_negative = 0
        self.frame_count = 0
        self.detection_config = detection_config
        self.iou_threshold = 0.5
        self.frame_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.frame_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    def process_frame(self, frame):
        """Landefeld-Erkennung mit Farbmaskierung"""
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Rote Farbbereiche
        lower_red1, upper_red1 = np.array([0, 50, 50]), np.array([10, 255, 255])
        lower_red2, upper_red2 = np.array([160, 50, 50]), np.array([180, 255, 255])
        
        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        red_mask = cv2.bitwise_or(mask1, mask2)

        # Rauschen reduzieren
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, self.detection_config["morphology_kernel"])
        red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_CLOSE, kernel, iterations=2)
        red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_OPEN, kernel)

        # Konturen finden
        contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            largest_contour = max(contours, key=cv2.contourArea)
            x, y, w, h = cv2.boundingRect(largest_contour)
            
            if w * h > self.detection_config["min_area"]:
                self.landefeld_box = [x, y, x + w, y + h]
                
                # Visualisierung
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.putText(frame, f"Landefeld (Y:{y}-{y+h})", (x, y - 10), 
                          cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        return frame

    def calculate_vertical_iou(self, box1, box2):
        """Berechnet IoU nur für Y-Achse (vertikale Position)"""
        if box1 is None or box2 is None:
            return 0.0
            
        # Extrahiere Y-Koordinaten
        y1_land, y2_land = box1[1], box1[3]
        y1_drone, y2_drone = box2[1], box2[3]
        
        # Berechne Überlappung
        y_top = max(y1_land, y1_drone)
        y_bottom = min(y2_land, y2_drone)
        
        if y_bottom <= y_top:
            return 0.0
            
        intersection = y_bottom - y_top
        union = (y2_land - y1_land) + (y2_drone - y1_drone) - intersection
        
        viou = intersection / union if union > 0 else 0.0
        
        # Debug-Ausgabe
        print(f"\nVertikale IoU Berechnung:")
        print(f"Landefeld Y-Bereich: {y1_land}-{y2_land} (Höhe: {y2_land-y1_land}px)")
        print(f"Drohne Y-Bereich: {y1_drone}-{y2_drone} (Höhe: {y2_drone-y1_drone}px)")
        print(f"Überlappung: {intersection}px | VIoU: {viou:.2f}")
        
        return viou

    def update_metrics(self, detections, viou):
        """Aktualisiert Metriken basierend auf vertikalem IoU"""
        if detections:
            if viou > self.iou_threshold:
                self.true_positive += 1
            else:
                self.false_positive += 1
        else:
            self.false_negative += 1

        precision, recall, f1, _ = precision_recall_fscore_support(
            [1] * (self.true_positive + self.false_negative) + [0] * self.false_positive,
            [1] * self.true_positive + [1] * self.false_positive + [0] * self.false_negative,
            average="binary", zero_division=0
        )
        return precision, recall, f1

    def run(self, model):
        """Hauptverarbeitung mit vertikaler IoU-Bewertung"""
        while self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                break

            self.frame_count += 1
            print(f"\n--- Frame {self.frame_count} ---")
            
            # 1. Landefeld erkennen
            frame = self.process_frame(frame)
            
            # 2. Drohnen erkennen
            results = model(frame)
            detections = []
            viou = 0.0
            
            for det in results.xyxy[0].tolist():  # xyxy Format
                x1, y1, x2, y2, conf, cls = det
                
                if int(cls) == 0 and conf > 0.7:  # Nur Drohnen mit Conf > 70%
                    x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                    detections.append([x1, y1, x2, y2])
                    
                    # Visualisierung
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
                    cv2.putText(frame, f"Drohne (Y:{y1}-{y2})", (x1, y1 - 10), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
                    
                    # Vertikalen IoU berechnen
                    if self.landefeld_box:
                        viou = self.calculate_vertical_iou(self.landefeld_box, [x1, y1, x2, y2])
                        cv2.putText(frame, f"VIoU: {viou:.2f}", (x1, y2 + 20), 
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
            
            # Metriken aktualisieren
            precision, recall, f1 = self.update_metrics(detections, viou)
            
            # Statusinfo
            status = f"Frame {self.frame_count} | VIoU: {viou:.2f} | Prec: {precision:.2f}"
            cv2.putText(frame, status, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            cv2.imshow("Vertikale Drohnenposition", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        self.cap.release()
        cv2.destroyAllWindows()
        print("\nFinale Auswertung:")
        print(f"True Positives: {self.true_positive} | False Positives: {self.false_positive}")
        print(f"False Negatives: {self.false_negative}")

if __name__ == "__main__":
    CONFIG = {
        "video_path": "C:/Users/Mahdi/Desktop/ML/Mahdi_Video/simple_record2.avi",
        "detection": {
            "morphology_kernel": (5, 5),
            "min_area": 500
        }
    }

    model = torch.hub.load('ultralytics/yolov5', 'custom', path=MODEL_PATH)
    model.conf = 0.7  # Confidence-Threshold
    
    system = DetectionSystem(CONFIG["video_path"], CONFIG["detection"])
    system.run(model)