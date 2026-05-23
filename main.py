from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from ai_brain import prezice_aglomeratie

# 1. SETUP-UL APLICAȚIEI
app = FastAPI(title="Backend Hackathon CTP")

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