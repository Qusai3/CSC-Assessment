from explainer import explain_phone

def _to_bool(v):
    return v in (1, True, "1", "true", "True", "YES", "yes", "Y", "y")

def _build_phone_info(user_requirements: dict, phone: dict) -> dict:
    # User brand preference (if exists)
    brand_pref = (
        user_requirements.get("brand")
        or user_requirements.get("brand_preference")
        or user_requirements.get("preferred_brand")
    )

    brand = phone.get("phone_brand")
    model = phone.get("phone_model") or phone.get("model_name") or phone.get("name")

    info = {
        "Phone name": model,
        "Brand": brand,
        "Price (USD)": phone.get("price_USD"),
        "Price range": phone.get("price_range"),

        "Brand preference (user)": brand_pref,
        "Brand matches preference": (brand_pref is None) or (str(brand).lower() == str(brand_pref).lower()),

        "Camera (back MP)": phone.get("camera_back_mp"),
        "Camera (front MP)": phone.get("camera_front_mp"),

        "Battery capacity (mAh)": phone.get("battery"),

        "RAM (GB)": phone.get("ram"),
        "Storage (GB)": phone.get("storage"),

        "Chipset / performance level": phone.get("Chipset"),

        "5G support": _to_bool(phone.get("5g")),

        "Display size (inch)": phone.get("Display_Size"),
        "Display type": "N/A",  # not in your dataset

        "Weight (g)": phone.get("Weight"),

        "Release year": phone.get("Year"),
    }
    return info

def recommend_with_ai(user_requirements: dict, ranked_phones: list, llm_call_fn, top_n=2) -> list:
    results = []

    for phone in ranked_phones[:top_n]:
        ai_explanation = explain_phone(user_requirements, phone, llm_call_fn)

        phone_name = phone.get("phone_model") or phone.get("model_name") or phone.get("name")

        results.append({
            "phone_name": phone_name,
            "phone_info": _build_phone_info(user_requirements, phone),
            "ai": ai_explanation
        })

    return results
