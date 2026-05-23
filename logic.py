# logic.py

from typing import List, Optional, Dict, Any, Union
from datetime import datetime, timezone
from pydantic import BaseModel, Field, validator
from geopy.distance import great_circle
import csv

# 1. Pydantic Schemas
class UserSession(BaseModel):
    user_id: str
    assigned_vehicle_id: Optional[str] = None
    last_seen: datetime

class BusLocation(BaseModel):
    vehicle_id: str
    route_id: str
    lat: float
    lon: float
    timestamp: int

class BusStop(BaseModel):
    stop_id: str
    name: str
    lat: float
    lon: float

class UserReport(BaseModel):
    status: str  # "LIBER", "MEDIU", "PLIN"
    timestamp: datetime
    weight: float = 1.0

    @validator('status')
    def validate_status(cls, v):
        allowed = {"LIBER", "MEDIU", "PLIN"}
        if v not in allowed:
            raise ValueError(f"status must be one of {allowed}")
        return v

# 2. Ingestie Date Statice (GTFS Static - Stațiile)

def load_stops(file_path: str = "stops.txt") -> List[BusStop]:
    """
    Citește un fișier CSV standard GTFS cu stații și returnează o listă de BusStop.
    """
    stops = []
    with open(file_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            try:
                stops.append(
                    BusStop(
                        stop_id=row['stop_id'],
                        name=row.get('stop_name', ''),
                        lat=float(row['stop_lat']),
                        lon=float(row['stop_lon'])
                    )
                )
            except Exception as e:
                # saltă rândurile corupte
                continue
    return stops

# 3. Ingestie Date Live și Filtrare (fetch_live_buses)

def fetch_live_buses(target_route_id: str, use_mock: bool = False) -> List[BusLocation]:
    """
    Fetch live GTFS-realtime data. Filtrează doar autobuzele de pe route_id dat.
    Dacă live data unavailable sau use_mock=True, returnează câteva mock-uri.
    """
    try:
        if use_mock:
            raise Exception("Mock requested.")
        import requests
        from google.transit import gtfs_realtime_pb2

        FEED_URL = "https://ctpcj.ro/gtfs-rt/vehicle-positions.pb"
        response = requests.get(FEED_URL, timeout=3)
        response.raise_for_status()
        feed = gtfs_realtime_pb2.FeedMessage()
        feed.ParseFromString(response.content)

        result = []
        for entity in feed.entity:
            if (
                entity.HasField("vehicle")
                and hasattr(entity.vehicle, "trip")
                and getattr(entity.vehicle.trip, "route_id", None) == target_route_id
            ):
                veh = entity.vehicle
                result.append(
                    BusLocation(
                        vehicle_id=veh.vehicle.id if hasattr(veh.vehicle, 'id') else "UNKNOWN",
                        route_id=veh.trip.route_id,
                        lat=veh.position.latitude if hasattr(veh.position, 'latitude') else 0.0,
                        lon=veh.position.longitude if hasattr(veh.position, 'longitude') else 0.0,
                        timestamp=int(veh.timestamp) if hasattr(veh, 'timestamp') else int(datetime.now(timezone.utc).timestamp())
                    )
                )
        return result
    except Exception: # fallback la mock
        # Locații lângă Piața Memorandumului, Cluj
        return [
            BusLocation(
                vehicle_id="CJ-01-CTP",
                route_id=target_route_id,
                lat=46.770439, lon=23.589924,
                timestamp=int(datetime.now(timezone.utc).timestamp())
            ),
            BusLocation(
                vehicle_id="CJ-02-CTP",
                route_id=target_route_id,
                lat=46.769684, lon=23.591210,
                timestamp=int(datetime.now(timezone.utc).timestamp())
            ),
            BusLocation(
                vehicle_id="CJ-03-CTP",
                route_id=target_route_id,
                lat=46.770010, lon=23.589500,
                timestamp=int(datetime.now(timezone.utc).timestamp())
            ),
        ]

# 4. Algoritmul Double Geofencing (Identificarea Autobuzului)

def detect_user_boarding(
    user_lat: float,
    user_lon: float,
    active_buses: List[BusLocation],
    stops: List[BusStop],
) -> Optional[str]:
    """
    returnează vehicle_id dacă userul e în stație (<30m) și există bus la <30m de user.
    """
    user_point = (user_lat, user_lon)
    # Pas 1: validare stație
    close_stops = [stop for stop in stops if great_circle(user_point, (stop.lat, stop.lon)).meters < 30]
    if not close_stops:
        return None

    # Pas 2: validare bus
    for bus in active_buses:
        bus_point = (bus.lat, bus.lon)
        if great_circle(user_point, bus_point).meters < 30:
            return bus.vehicle_id
    return None

# 5. Algoritmul de Aglomerație (Weighted Score & Time Decay)

def calculate_congestion_score(
    vehicle_id: str, 
    recent_reports: List[UserReport]
) -> Dict[str, Union[str, float]]:
    """
    Returnează media ponderată de aglomerație + status color, folosind time decay.
    """
    mapping = {
        "LIBER": 20,
        "MEDIU": 60,
        "PLIN": 100
    }
    now = datetime.now(timezone.utc)
    weighted_sum = 0.0
    total_weight = 0.0

    for report in recent_reports:
        dt_minutes = (now - report.timestamp).total_seconds() / 60
        decay = max(0.1, 1 - min(dt_minutes, 10)/10) if dt_minutes >= 0 else 1.0
        # decay: 1.0 (0m), 0.9 (1m), ..., 0.1 (10m+)
        base_score = mapping.get(report.status, 60)
        this_weight = report.weight * decay
        weighted_sum += base_score * this_weight
        total_weight += this_weight

    avg = weighted_sum / total_weight if total_weight > 0 else 0.0

    # Status color
    if avg < 40:
        status_color = "VERDE"
    elif avg < 80:
        status_color = "GALBEN"
    else:
        status_color = "ROSU"
    return {
        "vehicle_id": vehicle_id,
        "congestion_percentage": round(avg, 2),
        "status_color": status_color
    }
def count_active_passengers(
    target_vehicle_id: str, 
    all_sessions: List[UserSession], 
    max_idle_minutes: int = 15
) -> int:
    """
    Numără câți utilizatori sunt validați în acest moment în autobuzul specificat.
    Elimină automat utilizatorii care nu au mai trimis semnal GPS (au coborât/au închis app).
    """
    now = datetime.now(timezone.utc)
    active_count = 0
    
    for session in all_sessions:
        # 1. Verificăm dacă utilizatorul este mapat pe autobuzul nostru
        if session.assigned_vehicle_id == target_vehicle_id:
            # 2. Verificăm dacă sesiunea lui e încă proaspătă (să nu fi coborât acum o oră)
            dt_minutes = (now - session.last_seen).total_seconds() / 60
            if dt_minutes <= max_idle_minutes:
                active_count += 1
                
    return active_count

