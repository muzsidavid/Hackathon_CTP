import bcrypt
from database import creeaza_client

def creeaza_client_test(email, parola):
    # Hash-uim parola exact cum am stabilit în main.py pentru a respecta securitatea
    parola_hash = bcrypt.hashpw(parola.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    # Apelăm funcția direct din baza de date
    rezultat = creeaza_client(email, parola_hash)
    
    if rezultat:
        print(f"✅ Succes: Clientul {email} a fost creat!")
    else:
        print(f"❌ Eroare: Clientul {email} nu a putut fi creat (poate există deja).")

# --- Aici adaugi cei 2 clienți ---
creeaza_client_test("test1@hackathon.ro", "parola123")
creeaza_client_test("test2@hackathon.ro", "parola123")