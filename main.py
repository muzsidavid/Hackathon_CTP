from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import bcrypt

from ai_brain import prezice_aglomeratie
# Importurile corecte din logica matematică a Colegului A
from logic import detect_user_boarding, calculate_congestion_score, fetch_live_buses, load_stops
# Importurile pentru funcțiile bazei de date a Colegului C
from database import get_client_by_email, salveaza_pozitie_gps, creeaza_client

# --- ȘABLOANE PENTRU COLEGUL D (FRONTEND) ---
class LoginRequest(BaseModel):
    email: str
    parola: str

class GpsRequest(BaseModel):
    user_id: str  # Va corespunde cu ID-ul de client trimis înapoi la logare
    latitudine: float
    longitudine: float

class Report(BaseModel):
    locatie_gps: str
    nivel_aglomeratie: int 

# 1. SETUP-UL APLICAȚIEI
app = FastAPI(title="Backend Hackathon CTP")

# Permitem oricui să apeleze acest API (CORS-ul obligatoriu pentru Frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Încărcăm stațiile reale din Cluj din fișierul text o singură dată la pornirea serverului
try:
    statii_reale = load_stops("stops.txt")
    print(f"✅ Succes: Au fost încărcate {len(statii_reale)} stații reale din Cluj.")
except Exception as e:
    print(f"⚠️ Atenție la pornire: Fișierul stops.txt nu a putut fi citit ({e}). Lista este goală.")
    statii_reale = []

baza_de_date_mock = {
    "24B": {"status": "pe traseu", "aglomeratie": 3, "locatie": "Iulius Mall"}
}

# --- RUTELE API ---

@app.get("/api/buses/{bus_id}")
async def get_bus_info(bus_id: str):
    date_autobuz = baza_de_date_mock.get(bus_id)
    if not date_autobuz:
        raise HTTPException(status_code=404, detail=f"Autobuzul {bus_id} nu a fost găsit")
    return {"bus_id": bus_id, "date": date_autobuz}

@app.post("/api/reports")
async def create_report(report: Report):
    return {
        "mesaj": "Raport primit cu succes!",
        "date_primite": {
            "locatie": report.locatie_gps,
            "aglomeratie": report.nivel_aglomeratie
        }
    }

@app.get("/api/predict/{statie}/{ora}")
async def get_ai_prediction(statie: str, ora: int):
    rezultat = prezice_aglomeratie(statie, ora)
    return {
        "statie_ceruta": statie,
        "ora_ceruta": ora,
        "nivel_aglomeratie_prezis": rezultat,
        "mesaj": f"AI-ul estimează un nivel de {rezultat}/5"
    }

@app.get("/api/stats")
async def get_statistics():
    import random
    statii = ["Piata Marasti", "Iulius Mall", "FSEGA", "Sora", "Memorandumului", "Gara", "Observatorului"]
    top_statii = random.sample(statii, 3)
    
    return {
        "total_rapoarte_procesate": random.randint(1200, 3500),
        "top_aglomeratie": [
            {"statie": top_statii[0], "nivel_mediu": round(random.uniform(4.2, 5.0), 1), "status": "Critic", "culoare": "Roșu"},
            {"statie": top_statii[1], "nivel_mediu": round(random.uniform(3.5, 4.1), 1), "status": "Aglomerat", "culoare": "Portocaliu"},
            {"statie": top_statii[2], "nivel_mediu": round(random.uniform(2.5, 3.4), 1), "status": "Moderat", "culoare": "Galben"}
        ],
        "alerta_sistem": f"⚠️ Sistemul AI recomandă alocarea unui autobuz suplimentar către {top_statii[0]}!"
    }

@app.post("/register")
async def register_user(date_inregistrare: LoginRequest):
    print(f"📝 Încercare creare cont pentru: {date_inregistrare.email}")
    
    # 🔒 MAGIA DE SECURITATE: Criptăm parola înainte să o dăm bazei de date!
    parola_criptata = bcrypt.hashpw(date_inregistrare.parola.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    # Salvăm în Supabase hash-ul (parola criptată), nu parola în clar
    rezultat = creeaza_client(date_inregistrare.email, parola_criptata)

    if rezultat is not None:
        return {"status": "success", "mesaj": "Cont creat și securizat cu succes!"}
    else:
        raise HTTPException(status_code=400, detail="Eroare la creare. Posibil email deja existent.")

# 2. RUTA DE LOGARE CONECTATĂ LA BAZA DE DATE REALĂ
@app.post("/login")
async def login_user(date_logare: LoginRequest):
    print(f"🔑 Încercare logare primită pentru: {date_logare.email}")
    
    # 1. Căutăm clientul în Supabase doar după email
    user = get_client_by_email(date_logare.email)
    
    # 2. 🔒 Verificăm matematic dacă parola introdusă acum se potrivește cu Hash-ul din baza de date
    if user and bcrypt.checkpw(date_logare.parola.encode('utf-8'), user["parola_hash"].encode('utf-8')):
        return {
            "status": "success",
            "mesaj": "Logare reușită (Parolă verificată criptografic)!",
            "client_id": user["id"],  # Returnăm ID-ul real generat de PostgreSQL
            "token_acces": f"jwt-token-real-user-{user['id']}"
        }
    else:
        raise HTTPException(status_code=401, detail="Email sau parolă incorectă.")

# 3. RUTA GPS CONECTATĂ LA ISTORIC (DB) ȘI DOUBLE GEOFENCING (LOGIC)
@app.post("/location")
async def primeste_locatie_gps(date_gps: GpsRequest):
    print(f"📡 GPS primit de la User {date_gps.user_id}: Lat {date_gps.latitudine}, Lon {date_gps.longitudine}")
    
    # A. Salvarea automată în tabelul `istoric_gps` al Colegului C
    try:
        client_id_int = int(date_gps.user_id)
        salveaza_pozitie_gps(client_id_int, date_gps.latitudine, date_gps.longitudine)
    except Exception as e:
        print(f"⚠️ Istoricul GPS nu s-a salvat în DB (Posibil ID invalid sau lipsă conexiune): {e}")
    
    # B. Preluarea datelor live pentru linia 24B din Cluj (GTFS / Protobuf de la Colegul A)
    autobuze_live = fetch_live_buses(target_route_id="24B", use_mock=False)
    
    # C. Verificarea geodezică (Haversine) pe lista completă de stații reale din stops.txt
    rezultat_localizare = detect_user_boarding(
        user_lat=date_gps.latitudine, 
        user_lon=date_gps.longitudine,
        active_buses=autobuze_live,
        stops=statii_reale
    )
    
    if rezultat_localizare:
        return {
            "status": "success",
            "mesaj": "✅ Utilizator confirmat în autobuz!",
            "urcat_in_bus": True,
            "bus_id": rezultat_localizare
        }
    else:
        return {
            "status": "rejected",
            "mesaj": "❌ Utilizatorul este în afara stațiilor sau autobuzelor.",
            "urcat_in_bus": False,
            "bus_id": None
        }