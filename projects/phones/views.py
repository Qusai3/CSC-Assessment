#its for test only

# from django.http import StreamingHttpResponse
# import json
# import os
# import sys
# import importlib.util
# import os
# import sys
# import importlib.util
# from django.shortcuts import render
# from .utils.model_resolver import resolve_3d_model_url
# #from App.recommender import recommend_phones


# def find_repo_root(start_file):
#     cur = os.path.abspath(os.path.dirname(start_file))
#     while True:
#         candidate = os.path.join(cur, "..", "App", "recommender.py")
#         if os.path.isfile(candidate):
#             return os.path.abspath(os.path.join(cur, ".."))
#         candidate2 = os.path.join(cur, "App", "recommender.py")
#         if os.path.isfile(candidate2):
#             return cur
#         parent = os.path.dirname(cur)
#         if parent == cur:
#             raise RuntimeError("Could not locate App/recommender.py")
#         cur = parent

# ROOT_DIR = find_repo_root(__file__)
# APP_DIR = os.path.join(ROOT_DIR, "App")
# CHATBOTAI_DIR = os.path.join(APP_DIR, "chatbotAI")


# # 🔒 Ensure Python can import from these locations
# for p in (APP_DIR, CHATBOTAI_DIR):
#     if p not in sys.path:
#         sys.path.insert(0, p)


# from django.http import JsonResponse, HttpResponseBadRequest
# from django.shortcuts import render
# from django.views.decorators.csrf import csrf_exempt


# def _import_from_file(module_name, file_path):
#     if not os.path.isfile(file_path):
#         raise FileNotFoundError(f"Missing file: {file_path}")

#     spec = importlib.util.spec_from_file_location(module_name, file_path)
#     module = importlib.util.module_from_spec(spec)
#     spec.loader.exec_module(module)
#     return module


# # 🔒 Load backend modules explicitly
# recommender_mod = _import_from_file("recommender_mod", os.path.join(APP_DIR, "recommender.py"))
# service_mod     = _import_from_file("service_mod", os.path.join(APP_DIR, "service.py"))
# llm_mod         = _import_from_file("llm_mod", os.path.join(APP_DIR, "llm_client.py"))
# chatbot_mod     = _import_from_file("chatbot_mod", os.path.join(CHATBOTAI_DIR, "chatbot.py"))

# # 🔒 Bind functions used by views
# recommend_phones = recommender_mod.recommend_phones
# recommend_with_ai = service_mod.recommend_with_ai
# llm_call = llm_mod.llm_call
# chat_about_recommendations = chatbot_mod.chat_about_recommendations



# def preferences_page(request):
#         context = {
#         "brands": ["Apple", "Samsung", "Google", "OnePlus", "Xiaomi", "Oppo", "Vivo", "Realme"],
#         "ram_options": [2, 4, 6, 8, 12, 16],
#         "storage_options": [64, 128, 256, 512, 1024],
#         "chipset_options": ["entry-level", "mid-range", "flagship", "premium"],
#         "display_types": ["LCD", "AMOLED", "OLED", "IPS"],
#         "release_years": [2020, 2021, 2022, 2023, 2024],
#     }
#         return render(request, "phones/preferences.html", context)


# def results_page(request):
#     return render(request, "phones/results.html")


# def chat_page(request):
#     return render(request, "phones/chat.html")


# @csrf_exempt
# def api_recommend(request):
#     if request.method != "POST":
#         return JsonResponse({"error": "POST required"}, status=405)

#     try:
#         prefs = json.loads(request.body.decode("utf-8"))
#     except Exception:
#         return JsonResponse({"error": "Invalid JSON"}, status=400)

#     brands = prefs.get("brands") or []
#     brand = None
#     if len(brands) == 1:
#         brand = (brands[0] or "").strip().lower()

#     price_range = prefs.get("priceRange") or [None, None]
#     user_req = {
#         "price_min": price_range[0],
#         "price_max": price_range[1],
#         "brand": brand,
#         "min_back_camera": prefs.get("cameraResolution"),
#         "min_battery": prefs.get("batteryCapacity"),
#         "min_ram": prefs.get("ram"),
#         "min_storage": prefs.get("storage"),
#         "chipset": prefs.get("chipset") or None,
#         "need_5g": prefs.get("support5G"),
#         "min_display_size": prefs.get("displaySize"),
#         "max_weight": prefs.get("maxWeight"),
#         "min_year": prefs.get("releaseYear"),
#     }
#     user_req = {k: v for k, v in user_req.items() if v is not None}

#     # 1) Get ranked phones safely
#     try:
#         df = recommend_phones(top_n=2, **user_req)
#     except Exception as e:
#         return JsonResponse({"error": f"recommend_phones failed: {str(e)}"}, status=500)

#     ranked = []
#     if df is not None:
#         try:
#             ranked = df.to_dict(orient="records")
#         except Exception:
#             ranked = []

#     # If no candidates, return empty recommendations (still valid JSON)
#     if not ranked:
#         return JsonResponse({"preferences": prefs, "recommendations": []})

#     # 2) Ask LLM safely; if LLM fails, fallback to basic data (still valid JSON)
#     try:
#         ai_results = recommend_with_ai(
#             user_requirements=user_req,
#             ranked_phones=ranked,
#             llm_call_fn=llm_call,
#             top_n=2
#         ) or []
#     except Exception:
#         ai_results = []

#     def pick(d, *keys):
#         for k in keys:
#             if k in d and d.get(k) not in (None, "", "None"):
#                 return d.get(k)
#         return None

#     def build_specs(rank_row, info_row):
#         specs = {
#             "price": pick(rank_row, "price_USD", "Price (USD)", "price"),
#             "camera": pick(rank_row, "camera_back_mp", "Camera (back MP)", "camera_back"),
#             "battery": pick(rank_row, "battery", "BATTERY", "Battery capacity (mAh)"),
#             "ram": pick(rank_row, "ram", "RAM (GB)"),
#             "storage": pick(rank_row, "storage", "Storage (GB)"),
#             "chipset": pick(rank_row, "Chipset", "chipset", "Chipset / performance level"),
#             "display": pick(rank_row, "Display_Size", "Display size (inch)", "display"),
#             "weight": pick(rank_row, "Weight", "weight", "Weight (g)"),
#             "support5G": pick(rank_row, "5g", "5G_support", "5G support", "support5G"),
#         }

#         # fallback to AI phone_info if dataset missed something
#         fallback_map = {
#             "price": ("Price (USD)",),
#             "camera": ("Camera (back MP)",),
#             "battery": ("Battery capacity (mAh)",),
#             "ram": ("RAM (GB)",),
#             "storage": ("Storage (GB)",),
#             "chipset": ("Chipset / performance level",),
#             "display": ("Display size (inch)",),
#             "weight": ("Weight (g)",),
#             "support5G": ("5G support",),
#         }
#         for k, keys in fallback_map.items():
#             if specs[k] is None:
#                 specs[k] = pick(info_row, *keys)

#         return specs

#     # Fallback: if AI returns nothing, build 2 cards from ranked only
#     if not ai_results:
#         recommendations = []
#         for i, info in enumerate(ranked[:2]):
#             specs = build_specs(info, {})
#             recommendations.append({
#                 "id": i + 1,
#                 "name": (info.get("Phone name") or info.get("phone_model") or info.get("model") or "").strip() or
#                 f'{info.get("Brand","")} {info.get("Phone name","")}'.strip(),
#                 "matchScore": int(info.get("ui_score", 0) or 0),
#                 "specs": specs,
#                 "description": "Recommended based on your preferences.",
#                 "pros": [],
#                 "cons": [],
#             })
#         return JsonResponse({"preferences": prefs, "recommendations": recommendations})

#     # 3) Normal path: convert AI output to frontend format safely
#     recommendations = []
#     for i, r in enumerate(ai_results[:2]):
#         rank = ranked[i] if i < len(ranked) else {}
#         info = (r.get("phone_info") or {})
#         ai = (r.get("ai") or {})

#         specs = build_specs(rank, info)

#         recommendations.append({
#             "id": i + 1,
#             "name": (info.get("Phone name") or "").strip(),
#             "matchScore": int((rank.get("ui_score", 0)) or 0),
#             "specs": specs,
#             "description": ai.get("explanation", "") or "",
#             "pros": ai.get("pros", []) or [],
#             "cons": ai.get("cons", []) or [],
#         })

#     return JsonResponse({"preferences": prefs, "recommendations": recommendations})




# @csrf_exempt
# def api_chat(request):
#     if request.method != "POST":
#         return HttpResponseBadRequest("POST required")

#     try:
#         data = json.loads(request.body.decode("utf-8"))
#     except Exception:
#         return HttpResponseBadRequest("Invalid JSON")

#     user_message = (data.get("message") or "").strip()
#     recs = data.get("recommendations") or []
#     prefs = data.get("preferences") or {}

#     if not user_message:
#         return JsonResponse({"role": "assistant", "content": "Please type a question."})

#     if len(recs) < 2:
#         return JsonResponse({"role": "assistant", "content": "Need two phones to compare."})

#     reply = chat_about_recommendations(
#         user_req=prefs,
#         phone_a=recs[0],
#         phone_b=recs[1],
#         history=[],
#         user_message=user_message,
#         history_limit=6
#     )

#     return JsonResponse({"role": "assistant", "content": reply})
# @csrf_exempt
# def api_chat_stream(request):
#     if request.method != "POST":
#         return HttpResponseBadRequest("POST required")

#     try:
#         data = json.loads(request.body.decode("utf-8"))
#     except Exception:
#         return HttpResponseBadRequest("Invalid JSON")

#     user_message = (data.get("message") or "").strip()
#     recs = data.get("recommendations") or []
#     prefs = data.get("preferences") or {}

#     if not user_message:
#         return JsonResponse({"error": "Please type a question."}, status=400)

#     if len(recs) < 2:
#         return JsonResponse({"error": "Need two phones to compare."}, status=400)

#     def stream():
#         reply = chat_about_recommendations(
#             user_req=prefs,
#             phone_a=recs[0],
#             phone_b=recs[1],
#             history=[],
#             user_message=user_message,
#             history_limit=6
#         ) or ""

#         # chunk streaming (true token streaming will be done after you send llm_client/chatbot)
#         chunk_size = 25
#         for i in range(0, len(reply), chunk_size):
#             yield reply[i:i+chunk_size]

#     return StreamingHttpResponse(stream(), content_type="text/plain; charset=utf-8")
# def results_view(request):
#     # 1) Get recommended phones (already exists in your project)
#     recommendations = get_recommended_phones(request)

#     # 2) ADD THIS LOOP (this is the ONLY new part)
#     for phone in recommendations:
#         phone["model_3d_url"] = resolve_3d_model_url(
#             phone["phone_brand"]
#         )

#     # 3) Send to template (already exists)
#     return render(
#         request,
#         "phones/results.html",
#         {
#             "recommendations": recommendations
#         }
#     )














###above code its for test only#######




#Oficcial code
from django.http import StreamingHttpResponse, JsonResponse, HttpResponseBadRequest
import json
import os
import sys
import importlib.util

from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt

from .utils.model_resolver import resolve_3d_model_url


# =========================
# Locate App/ modules safely
# =========================
def find_repo_root(start_file):
    cur = os.path.abspath(os.path.dirname(start_file))
    while True:
        candidate = os.path.join(cur, "..", "App", "recommender.py")
        if os.path.isfile(candidate):
            return os.path.abspath(os.path.join(cur, ".."))
        candidate2 = os.path.join(cur, "App", "recommender.py")
        if os.path.isfile(candidate2):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            raise RuntimeError("Could not locate App/recommender.py")
        cur = parent


ROOT_DIR = find_repo_root(__file__)
APP_DIR = os.path.join(ROOT_DIR, "App")
CHATBOTAI_DIR = os.path.join(APP_DIR, "chatbotAI")

# Ensure Python can import from these locations
for p in (APP_DIR, CHATBOTAI_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)


def _import_from_file(module_name, file_path):
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"Missing file: {file_path}")
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# Load backend modules explicitly
recommender_mod = _import_from_file("recommender_mod", os.path.join(APP_DIR, "recommender.py"))
service_mod     = _import_from_file("service_mod", os.path.join(APP_DIR, "service.py"))
llm_mod         = _import_from_file("llm_mod", os.path.join(APP_DIR, "llm_client.py"))
chatbot_mod     = _import_from_file("chatbot_mod", os.path.join(CHATBOTAI_DIR, "chatbot.py"))

# Bind functions used by views
recommend_phones = recommender_mod.recommend_phones
recommend_with_ai = service_mod.recommend_with_ai
llm_call = llm_mod.llm_call
chat_about_recommendations = chatbot_mod.chat_about_recommendations


# =========================
# Pages
# =========================
def preferences_page(request):
    context = {
        "brands": ["Apple", "Samsung", "Google", "OnePlus", "Xiaomi", "Oppo", "Vivo", "Realme"],
        "ram_options": [2, 4, 6, 8, 12, 16],
        "storage_options": [64, 128, 256, 512, 1024],
        "chipset_options": ["entry-level", "mid-range", "flagship", "premium"],
        "display_types": ["LCD", "AMOLED", "OLED", "IPS"],
        "release_years": [2020, 2021, 2022, 2023, 2024, 2025],
    }
    return render(request, "phones/preferences.html", context)


def results_page(request):
    # This page is filled by JS calling api_recommend
    return render(request, "phones/results.html")


def chat_page(request):
    return render(request, "phones/chat.html")


# =========================
# Helpers
# =========================
def pick(d, *keys):
    for k in keys:
        if k in d and d.get(k) not in (None, "", "None"):
            return d.get(k)
    return None


def _extract_brand_lower(rank_row: dict, info_row: dict) -> str:
    b = (rank_row.get("phone_brand") or rank_row.get("Brand") or info_row.get("Brand") or "").strip().lower()
    return b


def build_specs(rank_row, info_row):
    specs = {
        "price": pick(rank_row, "price_USD", "Price (USD)", "price"),
        "camera": pick(rank_row, "camera_back_mp", "Camera (back MP)", "camera_back"),
        "battery": pick(rank_row, "battery", "BATTERY", "Battery capacity (mAh)"),
        "ram": pick(rank_row, "ram", "RAM (GB)"),
        "storage": pick(rank_row, "storage", "Storage (GB)"),
        "chipset": pick(rank_row, "Chipset", "chipset", "Chipset / performance level"),
        "display": pick(rank_row, "Display_Size", "Display size (inch)", "display"),
        "weight": pick(rank_row, "Weight", "weight", "Weight (g)"),
        "support5G": pick(rank_row, "5g", "5G_support", "5G support", "support5G"),
    }

    fallback_map = {
        "price": ("Price (USD)",),
        "camera": ("Camera (back MP)",),
        "battery": ("Battery capacity (mAh)",),
        "ram": ("RAM (GB)",),
        "storage": ("Storage (GB)",),
        "chipset": ("Chipset / performance level",),
        "display": ("Display size (inch)",),
        "weight": ("Weight (g)",),
        "support5G": ("5G support",),
    }
    for k, keys in fallback_map.items():
        if specs[k] is None:
            specs[k] = pick(info_row, *keys)

    return specs


# =========================
# API: Recommend
# =========================
@csrf_exempt
def api_recommend(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    try:
        prefs = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    brands = prefs.get("brands") or []
    brand = None
    if len(brands) == 1:
        brand = (brands[0] or "").strip().lower()

    price_range = prefs.get("priceRange") or [None, None]
    user_req = {
        "price_min": price_range[0],
        "price_max": price_range[1],
        "brand": brand,
        "min_back_camera": prefs.get("cameraResolution"),
        "min_battery": prefs.get("batteryCapacity"),
        "min_ram": prefs.get("ram"),
        "min_storage": prefs.get("storage"),
        "chipset": prefs.get("chipset") or None,
        "need_5g": prefs.get("support5G"),
        "min_display_size": prefs.get("displaySize"),
        "max_weight": prefs.get("maxWeight"),
        "min_year": prefs.get("releaseYear"),
    }
    user_req = {k: v for k, v in user_req.items() if v is not None}

    # 1) Get ranked phones safely
    try:
        df = recommend_phones(top_n=2, **user_req)
    except Exception as e:
        return JsonResponse({"error": f"recommend_phones failed: {str(e)}"}, status=500)

    ranked = []
    if df is not None:
        try:
            ranked = df.to_dict(orient="records")
        except Exception:
            ranked = []

    if not ranked:
        return JsonResponse({"preferences": prefs, "recommendations": []})

    # 2) Ask LLM safely; if LLM fails, fallback to basic data
    try:
        ai_results = recommend_with_ai(
            user_requirements=user_req,
            ranked_phones=ranked,
            llm_call_fn=llm_call,
            top_n=2
        ) or []
    except Exception:
        ai_results = []

    # Fallback: if AI returns nothing, build 2 cards from ranked only
    if not ai_results:
        recommendations = []
        for i, info in enumerate(ranked[:2]):
            specs = build_specs(info, {})
            brand_value = _extract_brand_lower(info, {})
            recommendations.append({
                "id": i + 1,
                "name": (info.get("Phone name") or info.get("phone_model") or info.get("model") or "").strip() or
                        f'{info.get("Brand","")} {info.get("Phone name","")}'.strip(),
                "matchScore": int(info.get("ui_score", 0) or 0),
                "specs": specs,
                "description": "Recommended based on your preferences.",
                "pros": [],
                "cons": [],
                "model_3d_url": resolve_3d_model_url(brand_value),  # ✅ ADDED
            })
        return JsonResponse({"preferences": prefs, "recommendations": recommendations})

    # 3) Normal path: convert AI output to frontend format
    recommendations = []
    for i, r in enumerate(ai_results[:2]):
        rank = ranked[i] if i < len(ranked) else {}
        info = (r.get("phone_info") or {})
        ai = (r.get("ai") or {})

        specs = build_specs(rank, info)
        brand_value = _extract_brand_lower(rank, info)

        recommendations.append({
            "id": i + 1,
            "name": (info.get("Phone name") or "").strip() or (rank.get("Phone name") or "").strip(),
            "matchScore": int((rank.get("ui_score", 0)) or 0),
            "specs": specs,
            "description": ai.get("explanation", "") or "",
            "pros": ai.get("pros", []) or [],
            "cons": ai.get("cons", []) or [],
            "model_3d_url": resolve_3d_model_url(brand_value),     # ✅ ADDED
        })

    return JsonResponse({"preferences": prefs, "recommendations": recommendations})


# =========================
# API: Chat
# =========================
@csrf_exempt
def api_chat(request):
    if request.method != "POST":
        return HttpResponseBadRequest("POST required")

    try:
        data = json.loads(request.body.decode("utf-8"))
    except Exception:
        return HttpResponseBadRequest("Invalid JSON")

    user_message = (data.get("message") or "").strip()
    recs = data.get("recommendations") or []
    prefs = data.get("preferences") or {}

    if not user_message:
        return JsonResponse({"role": "assistant", "content": "Please type a question."})

    if len(recs) < 2:
        return JsonResponse({"role": "assistant", "content": "Need two phones to compare."})

    reply = chat_about_recommendations(
        user_req=prefs,
        phone_a=recs[0],
        phone_b=recs[1],
        history=[],
        user_message=user_message,
        history_limit=6
    )

    return JsonResponse({"role": "assistant", "content": reply})


# @csrf_exempt
# def api_chat_stream(request):
    if request.method != "POST":
        return HttpResponseBadRequest("POST required")

    try:
        data = json.loads(request.body.decode("utf-8"))
    except Exception:
        return HttpResponseBadRequest("Invalid JSON")

    user_message = (data.get("message") or "").strip()
    recs = data.get("recommendations") or []
    prefs = data.get("preferences") or {}

    if not user_message:
        return JsonResponse({"error": "Please type a question."}, status=400)

    if len(recs) < 2:
        return JsonResponse({"error": "Need two phones to compare."}, status=400)

    def stream():
        reply = chat_about_recommendations(
            user_req=prefs,
            phone_a=recs[0],
            phone_b=recs[1],
            history=[],
            user_message=user_message,
            history_limit=6
        ) or ""

        chunk_size = 25
        for i in range(0, len(reply), chunk_size):
            yield reply[i:i+chunk_size]

    return StreamingHttpResponse(stream(), content_type="text/plain; charset=utf-8")
