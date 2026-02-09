from predict_requirements import predict_requirements

camp = {
    "current_occupancy": 600,
    "duration_days": 7,
    "population": {
        "children": 180,
        "elderly": 90
    },
    "health": {
        "injured": 50,
        "critical": 12
    },
    "infrastructure": {
        "tents_available": 80,
        "toilets_available": 15,
        "power_available": True
    },
    "environment": {
        "weather_severity": "high",
        "accessibility": "poor"
    }
}

result = predict_requirements(camp)
print(result)
