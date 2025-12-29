def rank_phones(user_req: dict, phones: list[dict]) -> list[dict]:
    budget_max = user_req.get("budget_max")
    ram_min = user_req.get("ram_min")
    storage_min = user_req.get("storage_min")
    prefer_5g = user_req.get("prefer_5g", False)

    # weights
    w_price = 2.0
    w_ram = 1.5
    w_storage = 1.2
    w_camera = 1.2
    w_battery = 1.0
    w_5g = 0.8

    ranked = []

    for p in phones:
        price = p.get("price_USD")
        ram = p.get("ram")
        storage = p.get("storage")
        cam = p.get("camera_back_mp")
        batt = p.get("battery") or p.get("BATTERY")

        # --- 5G normalization (SINGLE SOURCE OF TRUTH) ---
        raw_5g = p.get("5g", None)
        is5g = raw_5g in (1, True, "1", "true", "True", "YES", "yes", "Y", "y")

        # --- hard filters ---
        if prefer_5g and not is5g:
            continue
        if budget_max is not None and price is not None and price > budget_max:
            continue
        if ram_min is not None and ram is not None and ram < ram_min:
            continue
        if storage_min is not None and storage is not None and storage < storage_min:
            continue

        # --- scoring ---
        score = 0.0
        if price is not None and budget_max:
            score += w_price * (1.0 - min(price / budget_max, 1.0))
        if ram is not None:
            score += w_ram * (ram / 16.0)
        if storage is not None:
            score += w_storage * (storage / 512.0)
        if cam is not None:
            score += w_camera * (cam / 200.0)
        if batt is not None:
            score += w_battery * (batt / 6000.0)
        if is5g:
            score += w_5g

        p["_score"] = score
        ranked.append(p)

    ranked.sort(key=lambda x: x["_score"], reverse=True)
    return ranked
