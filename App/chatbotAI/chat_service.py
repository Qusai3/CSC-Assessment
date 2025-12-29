import os
import sys
import uuid
import json
import time
import logging
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from recommender import recommend_phones
from chatbot import chat_about_recommendations

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("chat_service")

# =========================
# SESSION PERSISTENCE
# =========================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # ...\App\chatbotAI
SESSIONS_FILE = os.path.join(BASE_DIR, "sessions.json")

# Simple in-memory sessions (synced to disk).
SESSIONS = {}


def _load_sessions() -> None:
    global SESSIONS
    if not os.path.exists(SESSIONS_FILE):
        SESSIONS = {}
        return

    try:
        with open(SESSIONS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                SESSIONS = data
            else:
                SESSIONS = {}
        logger.info(f"Loaded sessions: {len(SESSIONS)}")
    except Exception as e:
        logger.warning(f"Failed to load sessions.json ({e}). Starting fresh.")
        SESSIONS = {}


def _atomic_write_json(path: str, data: dict) -> None:
    # Atomic-ish on Windows: write temp then replace
    tmp_path = f"{path}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, path)


def _save_sessions() -> None:
    try:
        _atomic_write_json(SESSIONS_FILE, SESSIONS)
    except Exception as e:
        logger.warning(f"Failed to save sessions.json ({e}).")


# Load existing sessions at import time
_load_sessions()


# =========================
# NORMALIZATION
# =========================

def normalize_user_req(user_req: dict) -> dict:
    """
    Map frontend/CLI keys into recommend_phones() keys.
    Keeps compatibility even if UI uses different names.
    """
    return {
        "price_min": user_req.get("budget_min", user_req.get("price_min")),
        "price_max": user_req.get("budget_max", user_req.get("price_max")),
        "brand": user_req.get("brand"),
        "min_ram": user_req.get("ram_min", user_req.get("min_ram")),
        "min_storage": user_req.get("storage_min", user_req.get("min_storage")),
        "min_back_camera": user_req.get("back_camera_min", user_req.get("min_back_camera")),
        "min_battery": user_req.get("battery_min", user_req.get("min_battery")),
        "need_5g": user_req.get("prefer_5g", user_req.get("need_5g")),
        "min_year": user_req.get("year_min", user_req.get("min_year")),
        "max_weight": user_req.get("weight_max", user_req.get("max_weight")),
        "min_display_size": user_req.get("display_min", user_req.get("min_display_size")),
        "chipset": user_req.get("chipset"),
    }


# =========================
# PUBLIC API
# =========================

def start_chat_session(user_req: dict, top_n: int = 2):
    normalized = normalize_user_req(user_req)

    # Remove None keys so recommend_phones sees only explicit filters
    normalized = {k: v for k, v in normalized.items() if v is not None}

    logger.info(f"Starting session | user_req={user_req}")
    logger.info(f"Normalized filters | {normalized}")

    recs_df = recommend_phones(top_n=top_n, **normalized)
    recs = recs_df.to_dict(orient="records") if recs_df is not None and len(recs_df) else []

    logger.info(f"Recommendations returned: {len(recs)}")

    if len(recs) < 2:
        raise ValueError("Need 2 recommended phones to start chat.")

    session_id = str(uuid.uuid4())
    now_ts = int(time.time())

    SESSIONS[session_id] = {
        "created_at": now_ts,
        "updated_at": now_ts,
        "user_req_raw": user_req,
        "user_req_normalized": normalized,
        "phone_a": recs[0],
        "phone_b": recs[1],
        "history": []
    }

    _save_sessions()

    logger.info(f"Session created: {session_id}")
    return session_id, recs[0], recs[1]


def send_chat_message(session_id: str, message: str) -> str:
    s = SESSIONS.get(session_id)
    if not s:
        raise ValueError("Invalid session_id")

    logger.info(f"Chat message | session={session_id} | msg={message}")

    reply = chat_about_recommendations(
        user_req=s.get("user_req_raw", {}),
        phone_a=s.get("phone_a", {}),
        phone_b=s.get("phone_b", {}),
        history=s.get("history", []),
        user_message=message,
        history_limit=6
    )

    s["history"].append({"role": "user", "content": message})
    s["history"].append({"role": "assistant", "content": reply})
    s["updated_at"] = int(time.time())

    _save_sessions()

    return reply


def get_session(session_id: str) -> dict:
    """
    Optional helper if you want to show session data in the frontend later.
    """
    s = SESSIONS.get(session_id)
    if not s:
        raise ValueError("Invalid session_id")
    return s


def clear_sessions() -> None:
    """
    Optional helper for debugging.
    """
    global SESSIONS
    SESSIONS = {}
    _save_sessions()
