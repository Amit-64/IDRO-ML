import pandas as pd
import xgboost as xgb

# import your own files
from generate_training_data import generate_sample
from requirement_engine import calculate_requirements


def prepare_features(camp):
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


# ---------------- TRAIN FOOD MODEL ---------------- #

X = []
y_food = []

print("Generating training data...")

for _ in range(5000):
    camp, output = generate_sample()
    X.append(prepare_features(camp))
    y_food.append(output["daily_requirements"]["food_kg"])

df_X = pd.DataFrame(X)

print("Training food model...")

food_model = xgb.XGBRegressor(
    n_estimators=200,
    max_depth=6,
    learning_rate=0.08
)

food_model.fit(df_X, y_food)
food_model.save_model("food_model.json")

print("✅ Food model trained and saved as food_model.json")
