import json

SYSTEM_PROMPT = """
You are a smartphone expert assistant.

Your task:
Given user requirements and a phone specification, generate a JSON response with:
- explanation: ONE clear paragraph explaining why this phone fits the user
- pros: exactly 3 realistic advantages
- cons: exactly 3 realistic disadvantages

Rules:
- You may use general industry knowledge about smartphones (camera quality, chipset class, battery expectations).
- Do NOT invent specific specs that are not given (e.g. exact refresh rate).
- Avoid generic filler phrases.
- Be honest and practical.
- Write naturally, like a tech reviewer.
- Only reference features explicitly present in phone input. Do not mention modes (portrait, zoom, etc.) unless present.

Return ONLY valid JSON in this format:
{
  "explanation": "...",
  "pros": ["...", "...", "..."],
  "cons": ["...", "...", "..."]
}
"""

def build_prompt(user_requirements: dict, phone: dict) -> str:
    payload = {
        "user_requirements": user_requirements,
        "phone": phone
    }
    return SYSTEM_PROMPT + "\n\nINPUT:\n" + json.dumps(payload, ensure_ascii=False)

def explain_phone(user_requirements: dict, phone: dict, llm_call_fn) -> dict:
    prompt = build_prompt(user_requirements, phone)
    raw = llm_call_fn(prompt).strip()

    # ✅ REPLACED PART (robust JSON load)
    try:
        data = json.loads(raw)
    except Exception:
        start = raw.find("{")
        end = raw.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise ValueError("LLM did not return JSON:\n" + raw)
        data = json.loads(raw[start:end + 1])
    # ✅ END REPLACEMENT

    # Basic validation
    if "explanation" not in data:
        raise ValueError("Missing 'explanation' in AI output")
    if "pros" not in data or len(data["pros"]) != 3:
        raise ValueError("Pros must be exactly 3")
    if "cons" not in data or len(data["cons"]) != 3:
        raise ValueError("Cons must be exactly 3")

    return data
