import React, { useEffect, useRef, useState } from "react";
import { MapContainer, TileLayer, Marker, Popup, useMap } from "react-leaflet";
import L from "leaflet";

// Bus icon definition
const busIcon = new L.Icon({
  iconUrl:
    "https://cdn-icons-png.flaticon.com/512/61/61247.png",
  iconSize: [32, 32],
  iconAnchor: [16, 32],
  popupAnchor: [0, -32],
});

const CLUJ_CENTER = [46.7712, 23.5900];
const API_URL = "https://api.tranzy.ai/v1/opendata/vehicles";
const API_KEY = "aB3qUJPeaR4k98dY6u8zw9klW7ViCnLVW6sd3vSd";

// Helper: Move map to center only on initial mount
function MapInitializer() {
  const map = useMap();
  useEffect(() => {
    map.setView(CLUJ_CENTER, 14);
    // eslint-disable-next-line
  }, []);
  return null;
}

function useBusDataPolling() {
  const [busData, setBusData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const intervalRef = useRef(null);

  const fetchBusData = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch(API_URL, {
        headers: {
          "X-API-KEY": API_KEY,
        },
      });
      if (!response.ok) throw new Error(`HTTP Error ${response.status}`);
      const json = await response.json();
      setBusData(Array.isArray(json.vehicles) ? json.vehicles : []);
    } catch (err) {
      setError(String(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBusData();
    intervalRef.current = setInterval(fetchBusData, 10000); // exactly every 10 seconds
    return () => clearInterval(intervalRef.current);
    // eslint-disable-next-line
  }, []);

  return { busData, loading, error };
}

export default function ClujBusMap() {
  const { busData, loading, error } = useBusDataPolling();

  return (
    <div style={{ height: "600px", width: "100%", position: "relative" }}>
      <MapContainer
        center={CLUJ_CENTER}
        zoom={14}
        style={{ height: "100%", width: "100%" }}
        preferCanvas={true}
      >
        <MapInitializer />
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {!loading &&
          busData.map((bus) =>
            bus.latitude && bus.longitude ? (
              <Marker
                key={bus._id || bus.vehicle_id || `${bus.latitude},${bus.longitude}`}
                position={[bus.latitude, bus.longitude]}
                icon={busIcon}
              >
                <Popup>
                  <strong>Bus</strong>
                  <br />
                  {bus.vehicle_id || bus._id || "Unknown ID"}
                </Popup>
              </Marker>
            ) : null
          )}
      </MapContainer>
      {loading && (
        <div
          style={{
            position: "absolute",
            left: 16,
            top: 16,
            background: "white",
            padding: "4px 12px",
            borderRadius: "5px",
            boxShadow: "0 2px 6px rgba(0,0,0,0.13)",
            zIndex: 1000,
          }}
        >
          Loading buses...
        </div>
      )}
      {error && (
        <div
          style={{
            position: "absolute",
            left: 16,
            bottom: 16,
            background: "rgba(200,0,0,0.9)",
            color: "white",
            padding: "4px 12px",
            borderRadius: "5px",
            zIndex: 1000,
          }}
        >
          Error loading data: {error}
        </div>
      )}
    </div>
  );
}