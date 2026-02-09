from requirement_engine import calculate_requirements
import random


def generate_sample():
    people = random.randint(50, 1000)

    children = int(people * random.uniform(0.1, 0.4))
    elderly = int(people * random.uniform(0.05, 0.2))
    injured = int(people * random.uniform(0.01, 0.15))
    critical = int(injured * random.uniform(0.05, 0.3))

    camp = {
        "current_occupancy": people,
        "duration_days": random.randint(3, 14),
        "population": {
            "children": children,
            "elderly": elderly
        },
        "health": {
            "injured": injured,
            "critical": critical
        },
        "infrastructure": {
            "tents_available": random.randint(0, 200),
            "toilets_available": random.randint(0, 40),
            "power_available": True
        },
        "environment": {
            "weather_severity": random.choice(["low", "high"]),
            "accessibility": random.choice(["good", "poor"])
        }
    }

    output = calculate_requirements(camp)
    return camp, output
