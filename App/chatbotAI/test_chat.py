
import os, sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chat_service import start_chat_session, send_chat_message
user_req = dict(
    price_min=200,
    price_max=800,
    brand="samsung",
    min_ram=6,
    min_storage=128,
    min_back_camera=48,
    min_battery=4000,
    need_5g=True,
    min_year=2020,
    max_weight=200,
    min_display_size=6.0,
    chipset=None
)

session_id, a, b = start_chat_session(user_req, top_n=2)
print("Session:", session_id)
print("Phone A:", a["phone_brand"], a["phone_model"])
print("Phone B:", b["phone_brand"], b["phone_model"])

while True:
    msg = input("\nYou: ").strip()
    if msg.lower() in ("exit", "quit"):
        break
    ans = send_chat_message(session_id, msg)
    print("AI:", ans)
