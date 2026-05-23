// api_services.js - Logica de rețea a aplicației

// URL-ul serverului tău (pe Hotspot-ul tău)
const BASE_URL = "http://172.20.10.4:8000";

// 1. Funcția de Creare Cont
export async function registerUser(email, parola) {
    try {
        const response = await fetch(`${BASE_URL}/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email: email, parola: parola })
        });
        const data = await response.json();
        return { ok: response.ok, data: data };
    } catch (error) {
        console.error("❌ Eroare la rețea (Register):", error);
        return { ok: false, data: null };
    }
}

// 2. Funcția de Logare
export async function loginUser(email, parola) {
    try {
        const response = await fetch(`${BASE_URL}/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email: email, parola: parola })
        });
        const data = await response.json();
        return { ok: response.ok, data: data };
    } catch (error) {
        console.error("❌ Eroare la rețea (Login):", error);
        return { ok: false, data: null };
    }
}

// 3. Funcția de Urmărire GPS (Citire senzor telefon)
export function startGpsTracking(userId) {
    if (!navigator.geolocation) {
        alert("⚠️ Telefonul sau browserul tău nu suportă GPS!");
        return;
    }

    console.log("🛰️ Căutăm sateliți pentru locație...");

    // Trimitem locația o dată la 10 secunde către serverul tău
    setInterval(() => {
        navigator.geolocation.getCurrentPosition(async (position) => {
            const pachet_gps = {
                user_id: String(userId),
                latitudine: position.coords.latitude,
                longitudine: position.coords.longitude
            };

            try {
                const response = await fetch(`${BASE_URL}/location`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(pachet_gps)
                });
                const result = await response.json();
                console.log("📍 Status Server:", result.mesaj);
            } catch (error) {
                console.error("❌ Nu am putut trimite GPS-ul la server:", error);
            }
        }, (error) => {
            console.error("⚠️ Eroare senzor GPS:", error.message);
        }, {
            enableHighAccuracy: true // Forțăm precizia maximă pentru algoritmul lui A
        });
    }, 10000); 
}