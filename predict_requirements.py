import xgboost as xgb
import pandas as pd

from requirement_engine import calculate_requirements


def prepare_features(camp: dict) -> dict:
    people = camp["current_occupancy"]
    return {
        "people": people,
        "children_ratio": camp["population"]["children"] / people,
        "elderly_ratio": camp["population"]["elderly"] / people,
        "injured_ratio": camp["health"]["injured"] / people,
        "critical_ratio": camp["health"]["critical"] / max(1, camp["health"]["injured"]),
        "weather_high": 1 if camp["environment"]["weather_severity"] == "high" else 0,
        "access_poor": 1 if camp["environment"]["accessibility"] == "poor" else 0,
        "duration_days": camp["duration_days"]
    }


# -------- LOAD MODELS -------- #
food_model = xgb.XGBRegressor()
food_model.load_model("food_model.json")

water_model = xgb.XGBRegressor()
water_model.load_model("water_model.json")

medical_model = xgb.XGBRegressor()
medical_model.load_model("medical_model.json")

priority_model = xgb.XGBRegressor()
priority_model.load_model("priority_model.json")


def predict_requirements(camp: dict) -> dict:
    """
    Returns:
    {
      "daily_requirements": {"food_kg":..., "water_liters":..., "medical_kits":...},
      "priority_score": ...,
      "source": "ml" or "rules"
    }
    """
    try:
        features = pd.DataFrame([prepare_features(camp)])
        return {
            "daily_requirements": {
                "food_kg": int(food_model.predict(features)[0]),
                "water_liters": int(water_model.predict(features)[0]),
                "medical_kits": int(medical_model.predict(features)[0]),
            },
            "priority_score": round(float(priority_model.predict(features)[0]), 2),
            "source": "ml"
        }
    except Exception:
        # Safety fallback
        result = calculate_requirements(camp)
        result["source"] = "rules"
        return result
