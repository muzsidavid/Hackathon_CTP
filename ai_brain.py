import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
import random

print("🧠 Inițializare Creier AI...")

# 1. GENERĂM DATE ISTORICE FALSE (ca să aibă din ce învăța)
statii = ["Piata Marasti", "Iulius Mall", "FSEGA", "Sora", "Memorandumului", "Gara", "Observatorului", "Campus Hasdeu"]
date_istorice = []

for _ in range(500): # Generăm 500 de situații din trecut
    statie = random.choice(statii)
    ora = random.randint(6, 23) # Orele zilei
    
    # Logica pe care AI-ul trebuie să o "descopere" singur:
    # Dimineața (7-9) și la amiază (16-18) e mai aglomerat la FSEGA și Memorandumului
    if ora in [7, 8, 9, 16, 17, 18] and statie in ["FSEGA", "Memorandumului", "Campus Hasdeu"]:
        aglomeratie = random.randint(4, 5)
    else:
        aglomeratie = random.randint(1, 3)
        
    date_istorice.append({"statie": statie, "ora": ora, "aglomeratie": aglomeratie})

df = pd.DataFrame(date_istorice)

# 2. TRADUCEM CUVINTELE ÎN CIFRE PENTRU AI (Label Encoding)
encoder = LabelEncoder()
df['statie_cod'] = encoder.fit_transform(df['statie'])

# 3. ANTRENĂM MODELUL DE MACHINE LEARNING
X = df[['statie_cod', 'ora']] # Ce știe AI-ul (Input)
y = df['aglomeratie']         # Ce trebuie să ghicească (Output)

model = RandomForestRegressor(n_estimators=50, random_state=42)
model.fit(X, y)
print("✅ AI-ul a fost antrenat cu succes pe datele istorice!")

# 4. FUNCȚIA PE CARE O VA APELA "OSPĂTARUL" (main.py)
def prezice_aglomeratie(nume_statie: str, ora_viitoare: int):
    try:
        # Codificăm numele stației așa cum a învățat AI-ul
        statie_cod = encoder.transform([nume_statie])[0]
        
        # Facem predicția
        predictie = model.predict([[statie_cod, ora_viitoare]])[0]
        
        # Returnăm un număr rotunjit de la 1 la 5
        return round(predictie)
    except Exception as e:
        return f"Eroare AI: {e}"

# Test rapid ca să vezi că e deștept:
if __name__ == "__main__":
    print("\n--- TESTARE PREDICȚIE AI ---")
    print(f"Predicție FSEGA la ora 8:00 -> Nivel aglomerație: {prezice_aglomeratie('FSEGA', 8)}/5")
    print(f"Predicție Iulius Mall la ora 11:00 -> Nivel aglomerație: {prezice_aglomeratie('Iulius Mall', 11)}/5")