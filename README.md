<p align="center">
  <h1 align="center">🚨 IDRO-ML</h1>
  <p align="center">
    <strong>Intelligent Disaster Relief Optimizer — Machine Learning Pipeline</strong>
  </p>
  <p align="center">
    AI-powered resource allocation engine that predicts refugee camp needs and optimally matches NGO supplies using XGBoost and Linear Programming.
  </p>
  <p align="center">
    <a href="#features">Features</a> •
    <a href="#architecture">Architecture</a> •
    <a href="#installation">Installation</a> •
    <a href="#usage">Usage</a> •
    <a href="#project-structure">Project Structure</a> •
    <a href="#contributing">Contributing</a>
  </p>
</p>

---

## 🌍 Overview

**IDRO-ML** is the machine learning backbone of the IDRO (Intelligent Disaster Relief Optimizer) platform. During a disaster, humanitarian organizations face a critical challenge: **how to efficiently distribute limited food, water, and medical supplies across multiple refugee camps** — each with different population sizes, injury rates, and accessibility constraints.

IDRO-ML solves this by combining:
- **ML-based demand prediction** — XGBoost models forecast each camp's daily requirements for food, water, and medical kits
- **Optimization-based allocation** — PuLP linear programming engine assigns NGO resources to camps, minimizing total cost while respecting supply constraints, distance limits, and camp priority scores

---

## ✨ Features

- 🔮 **Predictive Requirement Estimation** — XGBoost models trained on simulated camp data predict food (kg), water (liters), and medical kit demands
- ⚖️ **Priority-Weighted Allocation** — Camps with higher injury rates, vulnerable populations, or harsh weather receive priority scoring
- 📦 **Optimal NGO-to-Camp Matching** — Linear programming minimizes logistics cost and prevents resource splitting across too many suppliers
- 📍 **Geospatial Distance Filtering** — Haversine-based distance computation ensures only nearby NGOs (within configurable radius) are considered
- 🧮 **Rule-Based Fallback Engine** — When ML models are unavailable, a deterministic requirement calculator provides baseline estimates
- 🧪 **Synthetic Training Data Generator** — Produces realistic camp scenarios for model training without needing real-world data

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        IDRO-ML Pipeline                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   Frontend Camp Data                                            │
│         │                                                       │
│         ▼                                                       │
│   ┌─────────────────────┐    ┌──────────────────────────────┐   │
│   │  predict_requirements│───▶│  XGBoost Models (JSON)       │   │
│   │  (ML Prediction)    │    │  • food_model.json           │   │
│   └─────────┬───────────┘    │  • medical_model.json        │   │
│             │                │  • priority_model.json        │   │
│             │ fallback       └──────────────────────────────┘   │
│             ▼                                                   │
│   ┌─────────────────────┐                                       │
│   │ requirement_engine  │                                       │
│   │ (Rule-Based Calc)   │                                       │
│   └─────────┬───────────┘                                       │
│             │                                                   │
│             ▼                                                   │
│   ┌─────────────────────┐    ┌──────────────────────────────┐   │
│   │ idro_allocation_    │───▶│  geo_utils                   │   │
│   │ pipeline            │    │  (Haversine Distance)        │   │
│   │ (Orchestrator)      │    └──────────────────────────────┘   │
│   └─────────┬───────────┘                                       │
│             │                                                   │
│             ▼                                                   │
│   ┌─────────────────────┐                                       │
│   │ high_end_allocator  │                                       │
│   │ (PuLP LP Solver)    │──────▶  Optimized Allocation Plan    │
│   └─────────────────────┘                                       │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
IDRO-ML/
│
├── idro_allocation_pipeline.py   # Main orchestrator — builds camps, attaches distances, runs allocation
├── predict_requirements.py       # ML prediction layer — uses XGBoost models to forecast camp needs
├── requirement_engine.py         # Rule-based fallback — calculates requirements from formulas
├── high_end_allocator.py         # LP optimizer — PuLP-based resource allocation engine
├── geo_utils.py                  # Geospatial utilities — Haversine distance calculation
├── generate_training_data.py     # Synthetic data generator — creates realistic camp samples
├── train_all_models.py           # Model training script — trains XGBoost models on generated data
│
├── food_model.json               # Pre-trained XGBoost model for food demand prediction
├── medical_model.json            # Pre-trained XGBoost model for medical kit prediction
├── priority_model.json           # Pre-trained XGBoost model for camp priority scoring
│
├── test_full_pipeline.py         # End-to-end pipeline tests
├── test_high_end_allocation.py   # Allocator-specific tests
└── test_prediction.py            # Prediction module tests
```

---

## 🚀 Installation

### Prerequisites

- Python 3.8+
- pip

### Setup

```bash
# Clone the repository
git clone https://github.com/Amit-64/IDRO-ML.git
cd IDRO-ML

# Install dependencies
pip install xgboost pandas pulp
```

---

## 📖 Usage

### 1. Training Models

Generate synthetic training data and train all XGBoost models:

```python
from train_all_models import prepare_features, train_model
from generate_training_data import generate_sample

# Generate training samples
samples = [generate_sample() for _ in range(5000)]

# Train models (food, medical, priority)
# Models are saved as JSON files for production use
```

### 2. Predicting Camp Requirements

```python
from predict_requirements import predict_requirements

camp = {
    "camp_id": "camp_001",
    "current_occupancy": 500,
    "lat": 28.6139,
    "lon": 77.2090,
    "population": {"children": 150, "elderly": 50},
    "health": {"injured": 40, "critical": 5},
    "environment": {
        "weather_severity": "high",
        "accessibility": "poor"
    },
    "infrastructure": {"tents_available": 30},
    "duration_days": 14
}

prediction = predict_requirements(camp)
# Returns: daily food_kg, water_liters, medical_kits, priority_score
```

### 3. Running the Full Pipeline

```python
from idro_allocation_pipeline import build_camps_for_allocator, attach_distances
from high_end_allocator import allocate_resources

# Define camps and NGOs
camps = [camp]  # list of camp dicts from frontend
ngos = [
    {"ngo_id": "ngo_A", "lat": 28.55, "lon": 77.10,
     "food_kg": 2000, "water_liters": 5000, "medical_kits": 50},
]

# Step 1: Predict requirements for all camps
camps_for_alloc = build_camps_for_allocator(camps)

# Step 2: Compute distances between camps and NGOs
camp_ngos = attach_distances(camps_for_alloc, ngos)

# Step 3: Optimize allocation
result = allocate_resources(
    camps=camps_for_alloc,
    ngos=camp_ngos["camp_001"],
    max_distance_km=50
)

print(result["status"])       # "Optimal" or error status
print(result["allocation"])   # NGO → camp resource assignments
print(result["unmet_needs"])  # Any remaining shortfalls
```

---

## 🔬 How It Works

### Demand Prediction

Each camp's data is transformed into ML features:

| Feature | Description |
|---|---|
| `people` | Current camp occupancy |
| `children_ratio` | Proportion of children in camp |
| `elderly_ratio` | Proportion of elderly in camp |
| `injured_ratio` | Proportion of injured people |
| `critical_ratio` | Critical cases among injured |
| `weather_high` | Binary flag for severe weather |
| `access_poor` | Binary flag for poor accessibility |
| `duration_days` | Expected duration of relief operation |

Three separate XGBoost models predict: **food demand**, **medical kit demand**, and **priority score**.

### Resource Allocation

The optimizer uses **linear programming** (PuLP with CBC solver) to:

1. **Minimize** total logistics cost (distance-weighted supply assignments)
2. **Respect** NGO supply limits (can't allocate more than an NGO has)
3. **Satisfy** camp demands (food, water, medical kits)
4. **Penalize** resource splitting (prefer fewer NGOs per camp for logistics simplicity)
5. **Filter** by distance (configurable max radius, default 50 km)

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| ML Models | [XGBoost](https://xgboost.readthedocs.io/) |
| Optimization | [PuLP](https://coin-or.github.io/pulp/) (CBC Solver) |
| Data Processing | [Pandas](https://pandas.pydata.org/) |
| Geospatial | Haversine formula (custom implementation) |
| Language | Python 3.8+ |

---

## 🧪 Testing

Run the test suite:

```bash
# Test the full pipeline
python test_full_pipeline.py

# Test the allocation engine
python test_high_end_allocation.py

# Test prediction models
python test_prediction.py
```

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

---

## 📄 License

This project is open source. See the repository for license details.

---

<p align="center">
  Built with ❤️ for humanitarian aid optimization
</p>
