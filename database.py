# database.py - Fișier temporar de legătură

def verifica_autentificare(email: str, parola: str):
    # Simulăm o logare de succes pentru un cont de test
    if email == "test@cluj.ro" and parola == "1234":
        return {"id": 1, "email": email}
    return None

def salveaza_pozitie_gps(client_id: int, lat: float, lon: float):
    # Simulăm salvarea în baza de date
    print(f"[DB MOCK] S-a salvat GPS pentru clientul {client_id}: Lat {lat}, Lon {lon}")
    return True