<<<<<<< HEAD
import os
from supabase import create_client, Client

# 1. CONFIGURARE CONEXIUNE
# Înlocuiește cu datele din dashboard-ul tău Supabase
SUPABASE_URL = "https://uwpibobpnyjltiwhhufj.supabase.co"
SUPABASE_KEY = "sb_secret_UR_55gF7hQ7eM4FSkXnjrw_elw5_F2V"

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# 2. FUNCȚII PENTRU TABELUL CLIENȚI
def creeaza_client(email: str, parola_hash: str):
    try:
        # Folosim exact numele coloanelor din schema ta ("e-mail", nu "email")
        response = supabase.table("clienti").insert({
            "e-mail": email,
            "parola_hash": parola_hash
        }).execute()
        return response.data
    except Exception as e:
        print(f"❌ Eroare la crearea clientului: {e}")
        return None

def get_client_by_email(email: str):
    try:
        response = supabase.table("clienti").select("*").eq("e-mail", email).execute()
        # Dacă există, returnăm primul rezultat găsit
        if len(response.data) > 0:
            return response.data[0]
        return None
    except Exception as e:
        print(f"❌ Eroare la căutare email: {e}")
        return None

# 3. FUNCȚII PENTRU ISTORIC GPS
def salveaza_gps(client_id: int, lat: float, lon: float, viteza: float = None):
    try:
        response = supabase.table("istoric_gps").insert({
            "client_id": client_id,
            "latitudine": lat,
            "longitudine": lon,
            "viteza_kmh": viteza
        }).execute()
        return response.data
    except Exception as e:
        print(f"❌ Eroare la salvarea GPS: {e}")
        return None
=======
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
>>>>>>> e21ff68bfb18b0ea7ab1b15e82b48ac077e558d4
