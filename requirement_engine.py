def calculate_requirements(camp):
    people = camp["current_occupancy"]
    injured = camp["health"]["injured"]
    critical = camp["health"]["critical"]

    children = camp["population"]["children"]
    elderly = camp["population"]["elderly"]

    weather = camp["environment"]["weather_severity"]
    access = camp["environment"]["accessibility"]

    # ---------- Base Needs ----------
    food = people * 0.8
    water = people * 3.5
    medical_kits = max(1, injured // 12)
    ors = injured * 2

    tents = max(0, (people // 5) - camp["infrastructure"]["tents_available"])
    toilets = max(0, (people // 25) - camp["infrastructure"]["toilets_available"])
    power_units = people // 150

    # ---------- Multipliers ----------
    if elderly / people > 0.15:
        medical_kits *= 1.15

    if children / people > 0.30:
        food *= 1.10

    if weather == "high":
        water *= 1.20

    # ---------- Priority Score ----------
    injured_ratio = injured / people
    elderly_ratio = elderly / people

    weather_risk = 0.2 if weather == "high" else 0.1
    access_risk = 0.2 if access == "poor" else 0.05

    priority = (
        injured_ratio * 0.4
        + elderly_ratio * 0.2
        + weather_risk
        + access_risk
    )

    priority = min(1, round(priority, 2))

    return {
        "daily_requirements": {
            "food_kg": round(food),
            "water_liters": round(water),
            "medical_kits": round(medical_kits),
            "oral_rehydration": round(ors)
        },
        "infrastructure_needs": {
            "tents": tents,
            "toilets": toilets,
            "power_units": power_units
        },
        "priority_score": priority
    }
