const output = document.getElementById("output");
const loginStatus = document.getElementById("loginStatus");
const sessionBanner = document.getElementById("sessionBanner");
const autoRefreshStatus = document.getElementById("autoRefreshStatus");

const state = {
  autoRefreshTimer: null,
  refreshMs: 10000,
};

function baseUrl() {
  return document.getElementById("apiBaseUrl").value.trim().replace(/\/+$/, "");
}

function show(data) {
  output.textContent = typeof data === "string" ? data : JSON.stringify(data, null, 2);
}

function saveLocalState() {
  const payload = {
    apiBaseUrl: document.getElementById("apiBaseUrl").value.trim(),
    clientId: document.getElementById("clientId").value.trim(),
    email: document.getElementById("email").value.trim(),
    token: localStorage.getItem("bus_token") || "",
  };
  localStorage.setItem("bus_ui_state", JSON.stringify(payload));
}

function loadLocalState() {
  let payload = {};
  try {
    payload = JSON.parse(localStorage.getItem("bus_ui_state") || "{}");
  } catch {
    payload = {};
  }

  if (payload.apiBaseUrl) document.getElementById("apiBaseUrl").value = payload.apiBaseUrl;
  if (payload.clientId) document.getElementById("clientId").value = payload.clientId;
  if (payload.email) document.getElementById("email").value = payload.email;
  if (payload.token) localStorage.setItem("bus_token", payload.token);
}

function renderSessionBanner() {
  const token = localStorage.getItem("bus_token");
  const clientId = document.getElementById("clientId").value.trim();
  if (token && clientId) {
    sessionBanner.textContent = `Autentificat | client_id=${clientId} | token salvat local`;
  } else {
    sessionBanner.textContent = "Neautentificat";
  }
}

function renderStatsSummary(data) {
  document.getElementById("statTotal").textContent = data.total_rapoarte_procesate ?? "-";

  const top = Array.isArray(data.top_aglomeratie) && data.top_aglomeratie.length > 0 ? data.top_aglomeratie[0] : null;
  document.getElementById("statTop").textContent = top ? `${top.statie} (${top.nivel_mediu}/5)` : "-";
  document.getElementById("statAlert").textContent = data.alerta_sistem || "-";
}

function setAutoRefreshRunning(isRunning) {
  if (isRunning) {
    autoRefreshStatus.textContent = `Auto-refresh activ la ${state.refreshMs / 1000}s`;
    document.getElementById("toggleAutoRefreshBtn").textContent = "Opreste auto-refresh";
  } else {
    autoRefreshStatus.textContent = "Auto-refresh oprit";
    document.getElementById("toggleAutoRefreshBtn").textContent = "Porneste auto-refresh";
  }
}

async function request(path, options = {}) {
  const url = `${baseUrl()}${path}`;
  const token = localStorage.getItem("bus_token");
  const response = await fetch(url, {
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {}),
    },
    ...options,
  });

  const text = await response.text();
  let payload = text;
  try {
    payload = JSON.parse(text);
  } catch {
    // Keep plain text payload.
  }

  if (!response.ok) {
    throw new Error(`HTTP ${response.status}: ${JSON.stringify(payload)}`);
  }
  return payload;
}

async function fetchStatsAndRender() {
  const data = await request("/api/stats");
  renderStatsSummary(data);
  show(data);
}

document.getElementById("saveConfigBtn").addEventListener("click", () => {
  saveLocalState();
  renderSessionBanner();
  show({ message: "Configurarea a fost salvata local." });
});

document.getElementById("loginForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const email = document.getElementById("email").value.trim();
  const parola = document.getElementById("password").value;

  try {
    const data = await request("/login", {
      method: "POST",
      body: JSON.stringify({ email, parola }),
    });
    loginStatus.textContent = `Login ok. client_id=${data.client_id}`;
    document.getElementById("clientId").value = data.client_id ?? "";

    if (data.token_acces) {
      localStorage.setItem("bus_token", data.token_acces);
    }
    saveLocalState();
    renderSessionBanner();
    show(data);
  } catch (error) {
    loginStatus.textContent = `Eroare login: ${error.message}`;
    show({ error: error.message });
  }
});

document.getElementById("gpsForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const user_id = document.getElementById("clientId").value.trim();
  const latitudine = Number(document.getElementById("lat").value);
  const longitudine = Number(document.getElementById("lon").value);

  try {
    const data = await request("/location", {
      method: "POST",
      body: JSON.stringify({ user_id, latitudine, longitudine }),
    });
    show(data);
  } catch (error) {
    show({ error: error.message });
  }
});

document.getElementById("reportForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const locatie_gps = document.getElementById("locationName").value.trim();
  const nivel_aglomeratie = Number(document.getElementById("crowdLevel").value);

  try {
    const data = await request("/api/reports", {
      method: "POST",
      body: JSON.stringify({ locatie_gps, nivel_aglomeratie }),
    });
    show(data);
  } catch (error) {
    show({ error: error.message });
  }
});

document.getElementById("predictForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const statie = encodeURIComponent(document.getElementById("predictStop").value.trim());
  const ora = Number(document.getElementById("predictHour").value);

  try {
    const data = await request(`/api/predict/${statie}/${ora}`);
    show(data);
  } catch (error) {
    show({ error: error.message });
  }
});

document.getElementById("busForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const busId = encodeURIComponent(document.getElementById("busId").value.trim());

  try {
    const data = await request(`/api/buses/${busId}`);
    show(data);
  } catch (error) {
    show({ error: error.message });
  }
});

document.getElementById("statsBtn").addEventListener("click", async () => {
  try {
    await fetchStatsAndRender();
  } catch (error) {
    show({ error: error.message });
  }
});

document.getElementById("toggleAutoRefreshBtn").addEventListener("click", async () => {
  if (state.autoRefreshTimer) {
    clearInterval(state.autoRefreshTimer);
    state.autoRefreshTimer = null;
    setAutoRefreshRunning(false);
    return;
  }

  try {
    await fetchStatsAndRender();
    state.autoRefreshTimer = setInterval(async () => {
      try {
        await fetchStatsAndRender();
      } catch (error) {
        show({ error: error.message });
      }
    }, state.refreshMs);
    setAutoRefreshRunning(true);
  } catch (error) {
    show({ error: error.message });
  }
});

loadLocalState();
renderSessionBanner();
setAutoRefreshRunning(false);
show("Ready. Frontend upgradat: sesiune locala + carduri stats + auto-refresh.");
