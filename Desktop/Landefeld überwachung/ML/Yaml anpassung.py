import yaml
import requests
import os

# Setze den Pfad zu deinem Dataset
dataset_path = r"C:\Users\Mahdi\Desktop\ML\BirdDetection.v3i.yolov5pytorch"

# Der Pfad zur data.yaml-Datei
data_yaml_path = dataset_path + r"\data.yaml"

# Dataset URL (beispielsweise von Roboflow)
dataset_url = "https://universe.roboflow.com/paulacava/bicycle_dec/dataset/1"  # Beispiel-URL

# Funktion zum Herunterladen des Datasets
def download_dataset(url, destination_folder):
    os.makedirs(destination_folder, exist_ok=True)
    response = requests.get(url)
    if response.status_code == 200:
        zip_file_path = os.path.join(destination_folder, "dataset.zip")
        with open(zip_file_path, 'wb') as f:
            f.write(response.content)
        print("Dataset heruntergeladen!")
    else:
        print(f"Fehler beim Herunterladen des Datasets. Status Code: {response.status_code}")

# Lade das Dataset herunter
download_dataset(dataset_url, dataset_path)

# Lade die YAML-Datei
with open(data_yaml_path, 'r') as file:
    data = yaml.safe_load(file)

# Drucke die aktuellen Daten, um sicherzustellen, dass du die richtige Datei lädst
print("Originale data.yaml-Inhalte:")
print(data)

# Ändere die Klassen-Nummer auf 1 für 'non_drone'
if 'names' in data:
    data['names'] = {1: 'non_drone'}  # Setze non_drone als Klasse 1

# Überprüfe die Änderungen
print("\nGeänderte data.yaml-Inhalte:")
print(data)

# Speichere die geänderte YAML-Datei
with open(data_yaml_path, 'w') as file:
    yaml.dump(data, file)

print(f"\nDie 'data.yaml'-Datei wurde erfolgreich aktualisiert auf {data_yaml_path}")

