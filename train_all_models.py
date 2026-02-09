import pandas as pd
import xgboost as xgb

from generate_training_data import generate_sample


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


def train_model(X, y, model_name):
    print(f"Training {model_name} model...")
    model = xgb.XGBRegressor(
        n_estimators=200,
        max_depth=6,
        learning_rate=0.08
    )
    model.fit(X, y)
    model.save_model(f"{model_name}_model.json")
    print(f"✅ {model_name}_model.json saved")


# ---------------- DATA GENERATION ---------------- #

X = []
y_food = []
y_water = []
y_medical = []
y_priority = []

print("Generating training data...")

for _ in range(6000):
    camp, output = generate_sample()
    X.append(prepare_features(camp))

    y_food.append(output["daily_requirements"]["food_kg"])
    y_water.append(output["daily_requirements"]["water_liters"])
    y_medical.append(output["daily_requirements"]["medical_kits"])
    y_priority.append(output["priority_score"])

df_X = pd.DataFrame(X)

# ---------------- TRAIN MODELS ---------------- #

train_model(df_X, y_food, "food")
train_model(df_X, y_water, "water")
train_model(df_X, y_medical, "medical")
train_model(df_X, y_priority, "priority")

print("\n🎉 ALL MODELS TRAINED SUCCESSFULLY")
