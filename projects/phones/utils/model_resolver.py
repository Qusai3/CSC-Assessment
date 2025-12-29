from django.conf import settings

BRAND_BASE_MAP = {
    "samsung": "models/samsung_s23_ultra_free.glb",
    "apple": "models/iphone_14_pro.glb",
    "xiaomi": "models/xiaomi_base.glb",
    "google": "models/google_pixel_phone.glb",
    "htc": "models/htc.glb",
    "huawei": "models/huawei_mate40pro.glb",
    "nothing": "models/nothing_phone_2.glb",
    "oppo": "models/oppo_a78_4g.glb",
}

def resolve_3d_model_url(brand: str) -> str:
    b = (brand or "").strip().lower()

    if b in BRAND_BASE_MAP:
        return f"{settings.STATIC_URL}{BRAND_BASE_MAP[b]}"

    return f"{settings.STATIC_URL}models/generic.glb"
