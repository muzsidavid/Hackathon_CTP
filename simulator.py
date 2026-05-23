import requests
import time
import random

# URL-ul serverului tău (lasă-l pe localhost pentru că rulezi simulatorul de pe același laptop)
API_URL = "http://127.0.0.1:8000/api/reports"

# Stații CTP pentru simulare
statii_cluj = [
    "Piata Marasti", "Iulius Mall", "FSEGA", 
    "Sora", "Memorandumului", "Gara", 
    "Observatorului", "Campus Hasdeu"
]

def genereaza_raport():
    # Alegem o stație la întâmplare
    locatie = random.choice(statii_cluj)
    # Generăm un nivel de aglomerație de la 1 la 5
    aglomeratie = random.randint(1, 5)
    
    date_trimise = {
        "locatie_gps": locatie,
        "nivel_aglomeratie": aglomeratie
    }
    
    try:
        # Trimitem datele către 'Ospătar' (main.py)
        response = requests.post(API_URL, json=date_trimise)
        if response.status_code == 200:
            print(f"✅ Raport trimis: {locatie} - Aglomerație: {aglomeratie}/5")
        else:
            print(f"❌ Eroare la trimitere: {response.status_code}")
    except Exception as e:
        print(f"Eroare de conexiune: {e}")

print("🚌 Pornim simulatorul de trafic CTP...")
print("Apasă CTRL+C pentru a-l opri.\n")

# Buclă infinită care trimite date la fiecare 4 secunde
while True:
    genereaza_raport()
    time.sleep(4) # Pauză de 4 secunde între raportări