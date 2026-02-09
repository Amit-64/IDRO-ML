from pulp import (
    LpProblem, LpMinimize, LpVariable, lpSum, LpStatus,
    PULP_CBC_CMD, LpBinary
)

RESOURCES = ["food_kg", "water_liters", "medical_kits"]


def allocate_resources(
    camps,
    ngos,
    max_distance_km=50,
    allow_shortage=True,
    split_penalty=800
):
    """
    camps format:
      [
        {
          "camp_id": "...",
          "priority": 0.xx,
          "requirements": {"food_kg":..., "water_liters":..., "medical_kits":...}
        }, ...
      ]

    ngos format (must contain distance_km already):
      [
        {
          "ngo_id": "...",
          "food_kg":..., "water_liters":..., "medical_kits":...,
          "distance_km": ...
        }, ...
      ]
    """

    # Safety: priority never 0
    for c in camps:
        if c.get("priority", 0) <= 0:
            c["priority"] = 0.01

    # Eligible pairs by distance
    eligible = []
    for camp in camps:
        for ngo in ngos:
            if ngo["distance_km"] <= max_distance_km:
                eligible.append((camp["camp_id"], ngo["ngo_id"]))

    if not eligible:
        return {
            "status": "infeasible_no_eligible_ngos",
            "allocation": {c["camp_id"]: [] for c in camps},
            "unmet_needs": {c["camp_id"]: c["requirements"].copy() for c in camps},
            "max_distance_km": max_distance_km
        }

    model = LpProblem("IDRO_Allocation_v2", LpMinimize)

    # Decision variables: x[camp, ngo, resource]
    x = {}
    # Binary variables to penalize splitting: y[camp, ngo]
    y = {}
    # Unmet needs variables (optional)
    u = {}

    for (cid, nid) in eligible:
        y[(cid, nid)] = LpVariable(f"use_{cid}_{nid}", cat=LpBinary)
        for r in RESOURCES:
            x[(cid, nid, r)] = LpVariable(f"{r}_{cid}_{nid}", lowBound=0)

    if allow_shortage:
        for camp in camps:
            cid = camp["camp_id"]
            for r in RESOURCES:
                u[(cid, r)] = LpVariable(f"unmet_{r}_{cid}", lowBound=0)

    # Objective:
    # 1) Minimize distance / priority * shipped
    # 2) Penalize using too many NGOs per camp
    # 3) Heavily penalize unmet needs (so it tries to satisfy demands)
    unmet_weight = 10_000

    # Build lookup maps
    dist_map = {n["ngo_id"]: n["distance_km"] for n in ngos}
    priority_map = {c["camp_id"]: c["priority"] for c in camps}

    model += ( 
        lpSum(
            (dist_map[nid] / priority_map[cid]) * (
                x[(cid, nid, "food_kg")] +
                x[(cid, nid, "water_liters")] / 5 +
                x[(cid, nid, "medical_kits")] * 10
            )
            for (cid, nid) in eligible
        )
        + split_penalty * lpSum(y[(cid, nid)] for (cid, nid) in eligible)
        + (unmet_weight * lpSum(u.values()) if allow_shortage else 0)
    )

    # Demand constraints
    for camp in camps:
        cid = camp["camp_id"]
        req = camp["requirements"]

        for r in RESOURCES:
            shipped = lpSum(
                x[(cid, nid, r)] for (c2, nid) in eligible if c2 == cid
            )
            if allow_shortage:
                model += shipped + u[(cid, r)] >= req[r]
            else:
                model += shipped >= req[r]

    # NGO capacity constraints
    ngo_caps = {n["ngo_id"]: n for n in ngos}
    for ngo in ngos:
        nid = ngo["ngo_id"]
        for r in RESOURCES:
            model += lpSum(
                x[(cid, nid, r)] for (cid, n2) in eligible if n2 == nid
            ) <= ngo_caps[nid][r]

    # Linking constraints: any shipment implies y=1
    bigM_food = max([n["food_kg"] for n in ngos] + [1])
    bigM_water = max([n["water_liters"] for n in ngos] + [1])
    bigM_med = max([n["medical_kits"] for n in ngos] + [1])

    for (cid, nid) in eligible:
        model += x[(cid, nid, "food_kg")] <= bigM_food * y[(cid, nid)]
        model += x[(cid, nid, "water_liters")] <= bigM_water * y[(cid, nid)]
        model += x[(cid, nid, "medical_kits")] <= bigM_med * y[(cid, nid)]

    # Solve silently
    solver = PULP_CBC_CMD(msg=False)
    model.solve(solver)

    status = LpStatus[model.status]

    allocation = {c["camp_id"]: [] for c in camps}
    unmet_needs = {c["camp_id"]: {r: 0 for r in RESOURCES} for c in camps}

    for camp in camps:
        cid = camp["camp_id"]

        for (c2, nid) in eligible:
            if c2 != cid:
                continue

            f = int(x[(cid, nid, "food_kg")].value() or 0)
            w = int(x[(cid, nid, "water_liters")].value() or 0)
            m = int(x[(cid, nid, "medical_kits")].value() or 0)

            if f or w or m:
                allocation[cid].append({
                    "ngo_id": nid,
                    "food_kg": f,
                    "water_liters": w,
                    "medical_kits": m,
                    "distance_km": dist_map[nid]
                })

        if allow_shortage:
            for r in RESOURCES:
                unmet_needs[cid][r] = int(u[(cid, r)].value() or 0)

    return {
        "status": status,
        "allocation": allocation,
        "unmet_needs": unmet_needs,
        "max_distance_km": max_distance_km
    }
