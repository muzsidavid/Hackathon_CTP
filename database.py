import os
from supabase import create_client, Client

# 1. CONFIGURARE CONEXIUNE
SUPABASE_URL = os.getenv("SUPABASE_URL", "https://uwpibobpnyjltiwhhufj.supabase.co")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "sb_secret_UR_55gF7hQ7eM4FSkXnjrw_elw5_F2V")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# 2. FUNCȚII PENTRU TABELUL CLIENȚI
def creeaza_client(email: str, parola_hash: str):
    try:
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
        if len(response.data) > 0:
            return response.data[0]
        return None
    except Exception as e:
        print(f"❌ Eroare la căutare email: {e}")
        return None

def verifica_autentificare(email: str, parola: str):
    client = get_client_by_email(email)
    if not client:
        return None
    if client.get("parola_hash") != parola:
        return None
    return {"id": client["id"], "email": client.get("e-mail", email)}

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

def salveaza_pozitie_gps(client_id: int, lat: float, lon: float):
    return salveaza_gps(client_id, lat, lon) is not None
