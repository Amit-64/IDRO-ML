from copy import deepcopy

from geo_utils import haversine_km
from predict_requirements import predict_requirements
from high_end_allocator import allocate_resources


def build_camps_for_allocator(raw_camps: list) -> list:
    """
    raw_camps: list of camps coming from frontend (each includes lat/lon + volunteer data)
    Returns camps formatted for allocator: camp_id + priority + requirements (food/water/medical)
    """
    camps_for_alloc = []

    for camp in raw_camps:
        pred = predict_requirements(camp)

        camps_for_alloc.append({
            "camp_id": camp["camp_id"],
            "lat": camp["lat"],
            "lon": camp["lon"],
            "priority": float(pred["priority_score"]),
            "requirements": {
                "food_kg": int(pred["daily_requirements"]["food_kg"]),
                "water_liters": int(pred["daily_requirements"]["water_liters"]),
                "medical_kits": int(pred["daily_requirements"]["medical_kits"]),
            },
            "prediction_source": pred["source"]
        })

    return camps_for_alloc


def attach_distances(camps_for_alloc: list, raw_ngos: list) -> dict:
    """
    Returns a dict camp_id -> NGOs list with computed distance_km for that camp.
    Each camp needs its own distance values.
    """
    camp_ngos = {}

    for camp in camps_for_alloc:
        cid = camp["camp_id"]
        camp_ngos[cid] = []

        for ngo in raw_ngos:
            d = haversine_km(camp["lat"], camp["lon"], ngo["lat"], ngo["lon"])
            camp_ngos[cid].append({
                "ngo_id": ngo["ngo_id"],
                "food_kg": int(ngo["food_kg"]),
                "water_liters": int(ngo["water_liters"]),
                "medical_kits": int(ngo["medical_kits"]),
                "distance_km": float(d)
            })

    return camp_ngos


def run_idro_allocation(
    raw_camps: list,
    raw_ngos: list,
    max_distance_km=50,
    allow_shortage=True,
    split_penalty=800
) -> dict:
    """
    Full end-to-end:
    raw camps (with lat/lon) -> ML predict -> build requirements/priority
    raw ngos  (with lat/lon) -> compute per-camp distances
    -> run allocator per camp set (global) using one distance per NGO PER CAMP

    NOTE: The allocator expects a single 'ngos' list with 'distance_km'.
    But distance depends on camp. To handle this correctly in a global optimizer,
    we create "virtual NGOs per camp" (camp-specific distance) by solving per camp in priority order.

    This is the safest "full-fledge" v1 for production demos.
    """

    camps_for_alloc = build_camps_for_allocator(raw_camps)
    camp_ngos = attach_distances(camps_for_alloc, raw_ngos)

    # Sort camps by priority (high -> low) and allocate sequentially,
    # updating NGO remaining inventory globally.
    camps_sorted = sorted(camps_for_alloc, key=lambda c: c["priority"], reverse=True)

    # Remaining inventory (global)
    remaining = {ngo["ngo_id"]: deepcopy(ngo) for ngo in raw_ngos}

    final_allocation = {}
    final_unmet = {}

    for camp in camps_sorted:
        cid = camp["camp_id"]

        # Build NGO list for this camp using remaining inventory + camp-specific distance
        ngos_for_this_camp = []
        for ngo in camp_ngos[cid]:
            nid = ngo["ngo_id"]
            ngos_for_this_camp.append({
                "ngo_id": nid,
                "food_kg": int(remaining[nid]["food_kg"]),
                "water_liters": int(remaining[nid]["water_liters"]),
                "medical_kits": int(remaining[nid]["medical_kits"]),
                "distance_km": float(ngo["distance_km"])
            })

        # Run allocator for single camp (still high-end optimization)
        single_camp_list = [{
            "camp_id": cid,
            "priority": camp["priority"],
            "requirements": camp["requirements"].copy()
        }]

        result = allocate_resources(
            camps=single_camp_list,
            ngos=ngos_for_this_camp,
            max_distance_km=max_distance_km,
            allow_shortage=allow_shortage,
            split_penalty=split_penalty
        )

        final_allocation[cid] = result["allocation"][cid]
        final_unmet[cid] = result["unmet_needs"][cid]

        # Update global remaining inventory after allocation
        for alloc in final_allocation[cid]:
            nid = alloc["ngo_id"]
            remaining[nid]["food_kg"] -= alloc["food_kg"]
            remaining[nid]["water_liters"] -= alloc["water_liters"]
            remaining[nid]["medical_kits"] -= alloc["medical_kits"]

    return {
        "camps_used": [
            {
                "camp_id": c["camp_id"],
                "priority": c["priority"],
                "requirements": c["requirements"],
                "prediction_source": c["prediction_source"]
            } for c in camps_sorted
        ],
        "allocation": final_allocation,
        "unmet_needs": final_unmet,
        "remaining_inventory": {
            nid: {
                "food_kg": remaining[nid]["food_kg"],
                "water_liters": remaining[nid]["water_liters"],
                "medical_kits": remaining[nid]["medical_kits"],
            } for nid in remaining
        },
        "policy": {
            "max_distance_km": max_distance_km,
            "allow_shortage": allow_shortage,
            "split_penalty": split_penalty
        }
    }
