from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ai_brain import prezice_aglomeratie
# 1. IMPORTUL CORECT (am potrivit denumirile cu ce a scris Colegul A în logic.py)
from logic import detect_user_boarding, calculate_congestion_score, fetch_live_buses, BusStop

# --- ȘABLOANE PENTRU COLEGUL D (FRONTEND) ---
class LoginRequest(BaseModel):
    email: str
    parola: str

class GpsRequest(BaseModel):
    user_id: str
    latitudine: float
    longitudine: float

class Report(BaseModel):
    locatie_gps: str
    nivel_aglomeratie: int 

# 1. SETUP-UL APLICAȚIEI
app = FastAPI(title="Backend Hackathon CTP")

# Permitem oricui să apeleze acest API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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

@app.post("/login")
async def login_user(date_logare: LoginRequest):
    print(f"Încercare logare primită pentru: {date_logare.email}")
    return {
        "status": "success",
        "mesaj": "Logare reușită, Frontend-ule!",
        "token_acces": "token-fals-de-hackathon-12345"
    }

@app.post("/location")
async def primeste_locatie_gps(date_gps: GpsRequest):
    print(f"📡 GPS primit de la {date_gps.user_id}: Lat {date_gps.latitudine}, Lon {date_gps.longitudine}")
    
    # TRUC PENTRU DEMO: Creăm o stație falsă fix lângă utilizator și aducem autobuze fake 
    # ca să nu dea fail algoritmul pentru că nu aveți încă un fișier cu stații oficiale.
    statie_mock = BusStop(stop_id="MOCK1", name="Statie Demo", lat=date_gps.latitudine, lon=date_gps.longitudine)
    autobuze_live = fetch_live_buses(target_route_id="24B", use_mock=True)
    
    # Chemăm funcția lui Colegu A cu TOȚI cei 4 parametri de care are nevoie
    rezultat_localizare = detect_user_boarding(
        user_lat=date_gps.latitudine, 
        user_lon=date_gps.longitudine,
        active_buses=autobuze_live,
        stops=[statie_mock]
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
            "mesaj": "❌ Ești prea departe de stație/traseu.",
            "urcat_in_bus": False,
            "bus_id": None
        }