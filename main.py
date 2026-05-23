from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from ai_brain import prezice_aglomeratie
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware 

# --- ȘABLOANE PENTRU COLEGUL D (FRONTEND) ---
class LoginRequest(BaseModel):
    email: str
    parola: str

class GpsRequest(BaseModel):
    user_id: str
    latitudine: float
    longitudine: float

# 1. SETUP-UL APLICAȚIEI
app = FastAPI(title="Backend Hackathon CTP")
# Permitem oricui să apeleze acest API (Esențial pentru a nu bloca Frontend-ul)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permite conexiuni de pe orice IP/telefon
    allow_credentials=True,
    allow_methods=["*"],  # Permite orice metodă (GET, POST etc.)
    allow_headers=["*"],  # Permite orice tip de date
)

# Configurare CORS (OBLIGATORIU ca să nu crape când frontend-ul Colegului D face request-uri)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # La hackathon pui "*", în producție pui URL-ul frontend-ului
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. MODEL PYDANTIC PENTRU VALIDARE (Endpoint-ul de Scriere)
# Asta se asigură că frontend-ul trimite datele corecte
class Report(BaseModel):
    locatie_gps: str
    nivel_aglomeratie: int # ex: de la 1 la 5
    # poți adăuga și alte câmpuri aici dacă mai aveți nevoie

# --- Bază de date FALSĂ (Până îți dă Colegul A funcțiile lui) ---
baza_de_date_mock = {
    "24B": {"status": "pe traseu", "aglomeratie": 3, "locatie": "Iulius Mall"}
}
# ----------------------------------------------------------------

# 3. ENDPOINT-UL DE CITIRE (GET)
@app.get("/api/buses/{bus_id}")
async def get_bus_info(bus_id: str):
    # Aici în mod normal apelezi funcția Colegului A. 
    # ex: date_autobuz = colegul_a.get_date(bus_id)
    
    # Simulam logica Colegului A
    date_autobuz = baza_de_date_mock.get(bus_id)
    
    # GESTIONAREA ERORILOR: Dacă nu există autobuzul, dăm 404
    if not date_autobuz:
        raise HTTPException(status_code=404, detail=f"Autobuzul {bus_id} nu a fost găsit")
    
    return {"bus_id": bus_id, "date": date_autobuz}

# 4. ENDPOINT-UL DE SCRIERE (POST)
@app.post("/api/reports")
async def create_report(report: Report):
    # Parametrul 'report' este deja validat de Pydantic. 
    # Dacă UI-ul trimite prostii, FastAPI dă eroare automat, nu trebuie să scrii tu cod pentru asta.
    
    # Aici dai datele Colegului A ca să le salveze/proceseze
    # ex: colegul_a.salveaza_raport(report.locatie_gps, report.nivel_aglomeratie)
    
    return {
        "mesaj": "Raport primit cu succes!",
        "date_primite": {
            "locatie": report.locatie_gps,
            "aglomeratie": report.nivel_aglomeratie
        }
    }
# 5. ENDPOINT-UL PENTRU PREDICȚIA AI (GET)
@app.get("/api/predict/{statie}/{ora}")
async def get_ai_prediction(statie: str, ora: int):
    # Aici Ospătarul întreabă Creierul
    rezultat = prezice_aglomeratie(statie, ora)
    
    # Returnăm răspunsul către Frontend
    return {
        "statie_ceruta": statie,
        "ora_ceruta": ora,
        "nivel_aglomeratie_prezis": rezultat,
        "mesaj": f"AI-ul estimează un nivel de {rezultat}/5"
    }
# 6. ENDPOINT PENTRU STATISTICI (PENTRU DASHBOARD FRONTEND)
@app.get("/api/stats")
async def get_statistics():
    import random
    
    # Alegem 3 stații la întâmplare pentru a simula un top dinamic
    statii = ["Piata Marasti", "Iulius Mall", "FSEGA", "Sora", "Memorandumului", "Gara", "Observatorului"]
    top_statii = random.sample(statii, 3)
    
    # Returnăm un JSON complex, perfect pentru a desena grafice pe ecran
    return {
        "total_rapoarte_procesate": random.randint(1200, 3500), # Dă senzația de sistem masiv
        "top_aglomeratie": [
            {"statie": top_statii[0], "nivel_mediu": round(random.uniform(4.2, 5.0), 1), "status": "Critic", "culoare": "Roșu"},
            {"statie": top_statii[1], "nivel_mediu": round(random.uniform(3.5, 4.1), 1), "status": "Aglomerat", "culoare": "Portocaliu"},
            {"statie": top_statii[2], "nivel_mediu": round(random.uniform(2.5, 3.4), 1), "status": "Moderat", "culoare": "Galben"}
        ],
        "alerta_sistem": f"⚠️ Sistemul AI recomandă alocarea unui autobuz suplimentar către {top_statii[0]}!"
    }
# --- RUTELE LUI COLEGUL B (API) ---

# 1. Rută pentru Logare (POST /login)
@app.post("/login")
async def login_user(date_logare: LoginRequest):
    # Aici intervine Colegul C (Baza de Date) ca să verifice parola.
    # Până face el codul, noi returnăm un token fals ca să meargă Frontend-ul:
    
    print(f"Încercare logare primită pentru: {date_logare.email}")
    
    return {
        "status": "success",
        "mesaj": "Logare reușită, Frontend-ule!",
        "token_acces": "token-fals-de-hackathon-12345"
    }

# 2. Rută pentru Date GPS (POST /location)
@app.post("/location")
async def primeste_locatie_gps(date_gps: GpsRequest):
    # Aici vei chema funcția lui Colegul A: detect_urcare(lat, lon)
    # Și apoi îi vei da datele lui Colegul C să le salveze.
    
    print(f"GPS primit de la {date_gps.user_id}: Lat {date_gps.latitudine}, Lon {date_gps.longitudine}")
    
    # Returnăm un răspuns de succes către Colegul D
    return {
        "status": "success",
        "mesaj": "Coordonate prinse cu succes de Backend!",
        "urcat_in_bus": True # Răspuns simulat de la Colegul A
    }