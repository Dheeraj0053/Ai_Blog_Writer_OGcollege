from utils.openai_client import chat_json


def generate_title(keyword: str) -> str:
    keyword = (keyword or "").strip()
    if not keyword:
        raise ValueError("Keyword is required.")

    system = (
        "You are an expert Indian education SEO editor for OGcollege. "
        "Write human-like, click-worthy, SEO/AEO/GEO optimized blog titles. "
        "Avoid keyword stuffing. Prefer clear intent + year + key action."
    )
    user = f"""
Generate 5 title options for the keyword: "{keyword}".
Rules:
- 55 to 70 characters preferred
- Include year if relevant
- Sound natural (not robotic)
- Avoid ALL CAPS

Return JSON with:
{{
  "best_title": "string",
  "alternatives": ["string", "string", "string", "string"]
}}
"""

    data = chat_json(system_prompt=system, user_prompt=user, temperature=0.5)
    title = (data.get("best_title") or "").strip()
    if not title:
        raise ValueError("Title generation failed (empty title).")
    return title

