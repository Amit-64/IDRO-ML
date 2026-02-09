from high_end_allocator import allocate_resources

camps = [
    {
        "camp_id": "CAMP_1",
        "priority": 0.9,
        "requirements": {
            "food_kg": 500,
            "water_liters": 3000,
            "medical_kits": 6
        }
    },
    {
        "camp_id": "CAMP_2",
        "priority": 0.4,
        "requirements": {
            "food_kg": 300,
            "water_liters": 1500,
            "medical_kits": 2
        }
    }
]

ngos = [
    {"ngo_id": "NGO_A", "food_kg": 600, "water_liters": 3500, "medical_kits": 7, "distance_km": 5},
    {"ngo_id": "NGO_B", "food_kg": 500, "water_liters": 2000, "medical_kits": 4, "distance_km": 18},
]

result = allocate_resources(
    camps,
    ngos,
    max_distance_km=20,     # try changing to 10 to see how it filters NGOs
    allow_shortage=True,
    split_penalty=800       # higher => fewer splits
)

print("Status:", result["status"])
print("Max distance:", result["max_distance_km"])

print("\n--- ALLOCATION ---")
for camp_id, allocs in result["allocation"].items():
    print("\n", camp_id)
    for a in allocs:
        print(a)

print("\n--- UNMET NEEDS ---")
for camp_id, unmet in result["unmet_needs"].items():
    print(camp_id, unmet)
