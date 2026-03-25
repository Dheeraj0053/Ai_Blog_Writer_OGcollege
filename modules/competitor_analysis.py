from typing import Any, Dict

from utils.openai_client import chat_json


def analyze_competitors(keyword: str) -> Dict[str, Any]:
    keyword = (keyword or "").strip()
    if not keyword:
        raise ValueError("Keyword is required.")

    system = (
        "You are a senior content strategist for OGcollege. "
        "Analyze competitor coverage patterns and propose a better structure. "
        "Competitors: Shiksha, Careers360, CollegeDunia, PW Live. "
        "Do NOT browse the web; infer typical coverage and give practical gaps."
    )
    user = f"""
Keyword/topic: "{keyword}"

Task:
- For each competitor (Shiksha, Careers360, CollegeDunia, PW Live), list likely common H2 headings they use.
- Identify content gaps and what OGcollege should add to be better.
- Suggest a recommended OGcollege outline (3-5 main H2s) + 1-2 useful tables.

Return JSON:
{{
  "competitors": [
    {{
      "name": "Shiksha",
      "likely_headings": ["..."],
      "gaps_to_improve": ["..."]
    }}
  ],
  "common_headings": ["..."],
  "recommended_outline": [
    {{
      "h2": "string",
      "what_to_cover": ["..."],
      "suggested_tables": ["..."]
    }}
  ],
  "improvement_suggestions": ["..."]
}}
"""

    return chat_json(system_prompt=system, user_prompt=user, temperature=0.4)

