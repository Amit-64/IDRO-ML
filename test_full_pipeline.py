from pprint import pprint
from idro_allocation_pipeline import run_idro_allocation

# Camps coming from frontend (includes lat/lon)
raw_camps = [
    {
        "camp_id": "CAMP_1",
        "lat": 19.0760,
        "lon": 72.8777,
        "current_occupancy": 600,
        "duration_days": 7,
        "population": {"children": 180, "elderly": 90},
        "health": {"injured": 50, "critical": 12},
        "environment": {"weather_severity": "high", "accessibility": "poor"}
    },
    {
        "camp_id": "CAMP_2",
        "lat": 19.1200,
        "lon": 72.8500,
        "current_occupancy": 420,
        "duration_days": 5,
        "population": {"children": 140, "elderly": 55},
        "health": {"injured": 18, "critical": 3},
        "environment": {"weather_severity": "low", "accessibility": "good"}
    }
]

# NGOs coming from frontend (includes lat/lon)
raw_ngos = [
    {"ngo_id": "NGO_A", "lat": 19.1000, "lon": 72.8600, "food_kg": 800, "water_liters": 5000, "medical_kits": 10},
    {"ngo_id": "NGO_B", "lat": 19.2000, "lon": 72.9200, "food_kg": 600, "water_liters": 3000, "medical_kits": 6},
]

result = run_idro_allocation(
    raw_camps=raw_camps,
    raw_ngos=raw_ngos,
    max_distance_km=50,
    allow_shortage=True,
    split_penalty=1200
)

pprint(result)
