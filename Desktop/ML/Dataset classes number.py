import os

# Setze den Pfad zu deinem Dataset
dataset_path = r"C:\Users\Mahdi\Desktop\ML\BirdDetection.v3i.yolov5pytorch"

# Der Ordner, der die Label-Dateien enthält (normalerweise 'train/labels', 'valid/labels', etc.)
labels_path = os.path.join(dataset_path, 'train/labels')  # Passen Sie diesen Pfad an

# Funktion zum Anpassen der Klassennummern in den Label-Dateien
def adjust_labels(labels_folder):
    for filename in os.listdir(labels_folder):
        if filename.endswith(".txt"):
            label_file_path = os.path.join(labels_folder, filename)
            
            with open(label_file_path, 'r') as file:
                lines = file.readlines()
            
            # Öffne die Datei zum Schreiben
            with open(label_file_path, 'w') as file:
                for line in lines:
                    # Trenne die Zeile in Komponenten
                    parts = line.strip().split()
                    class_id = int(parts[0])
                    
                    # Setze alle Klassen auf '1' (non_drone)
                    parts[0] = '1'  # Setze die Klasse auf '1' für 'non_drone'
                    
                    # Schreibe die geänderte Zeile zurück in die Datei
                    file.write(' '.join(parts) + '\n')
            
            print(f"Label-Datei angepasst: {label_file_path}")

# Labels im Trainings-, Validierungs- und Testset anpassen
adjust_labels(os.path.join(dataset_path, 'train/labels'))
adjust_labels(os.path.join(dataset_path, 'valid/labels'))
adjust_labels(os.path.join(dataset_path, 'test/labels'))

print("Alle Label-Dateien wurden erfolgreich angepasst.")
