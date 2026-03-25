from __future__ import annotations

import re
from typing import Any, Dict, List

from utils.openai_client import chat_json


def _slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"\s+", "-", text)
    text = re.sub(r"-{2,}", "-", text)
    return text[:80].strip("-")


def generate_blog(*, keyword: str, title: str, competitor_analysis: Dict[str, Any]) -> Dict[str, Any]:
    keyword = (keyword or "").strip()
    title = (title or "").strip()
    if not keyword:
        raise ValueError("Keyword is required.")
    if not title:
        raise ValueError("Title is required.")

    schema: Dict[str, Any] = {
        "type": "object",
        "additionalProperties": False,
        "required": [
            "title",
            "description",
            "slug",
            "image_alt_text",
            "keywords",
            "category",
            "tags",
            "key_takeaway",
            "sections",
            "conclusion",
            "verified_sources",
            "faqs",
            "gemini_image_prompt",
        ],
        "properties": {
            "title": {"type": "string"},
            "description": {"type": "string"},
            "slug": {"type": "string"},
            "image_alt_text": {"type": "string"},
            "keywords": {"type": "array", "minItems": 5, "maxItems": 6, "items": {"type": "string"}},
            "category": {"type": "string"},
            "tags": {"type": "array", "minItems": 4, "maxItems": 5, "items": {"type": "string"}},
            "key_takeaway": {"type": "string"},
            "sections": {
                "type": "array",
                "minItems": 3,
                "maxItems": 5,
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["h2", "intro", "subsections", "tables"],
                    "properties": {
                        "h2": {"type": "string"},
                        "intro": {"type": "string"},
                        "subsections": {
                            "type": "array",
                            "minItems": 1,
                            "items": {
                                "type": "object",
                                "additionalProperties": False,
                                "required": ["h3", "content"],
                                "properties": {
                                    "h3": {"type": "string"},
                                    "content": {"type": "string"},
                                },
                            },
                        },
                        "tables": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "additionalProperties": False,
                                "required": ["title", "headers", "rows"],
                                "properties": {
                                    "title": {"type": "string"},
                                    "headers": {"type": "array", "minItems": 2, "items": {"type": "string"}},
                                    "rows": {
                                        "type": "array",
                                        "items": {"type": "array", "minItems": 2, "items": {"type": "string"}},
                                    },
                                },
                            },
                        },
                    },
                },
            },
            "conclusion": {"type": "string"},
            "verified_sources": {"type": "array", "minItems": 4, "maxItems": 6, "items": {"type": "string"}},
            "faqs": {
                "type": "array",
                "minItems": 3,
                "maxItems": 5,
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["q", "a"],
                    "properties": {"q": {"type": "string"}, "a": {"type": "string"}},
                },
            },
            "gemini_image_prompt": {"type": "string"},
        },
    }

    system = (
        "You write OGcollege-style education blogs for Indian students. "
        "Output MUST be valid JSON matching the provided schema. "
        "Be accurate and avoid fabricating exact dates unless clearly stated as 'expected' or 'tentative'. "
        "Use clear, student-friendly language. Keep it human and helpful."
    )

    outline_hint: List[str] = []
    try:
        for item in (competitor_analysis.get("recommended_outline") or [])[:5]:
            outline_hint.append(str(item.get("h2")))
    except Exception:
        outline_hint = []

    user = f"""
Keyword: "{keyword}"
Chosen title: "{title}"

Competitor/structure guidance (JSON, for reference):
{competitor_analysis}

Write the full blog in OGcollege structure with:
- Description 70-100 words
- Slug SEO-friendly
- Keywords 5-6
- Tags 4-5
- Key Takeaway 50-80 words
- 3-5 H2 main sections. Each section: short intro + subsections + at least 0-1 table if relevant.
- Conclusion 80-120 words
- Verified sources 4-6 (official pages, exam authorities, credible sites). Use plain URLs as strings.
- FAQs 3-5 with concise, correct answers.
- Gemini image prompt: realistic, editorial-style image; no text; 1200x565 wide banner; related to topic.

If the topic is about a registration/exam (like COMEDK UGET), include helpful tables such as:
- Important dates (expected/tentative if unsure)
- Eligibility + fees snapshot
- Steps to apply/checklist

Optional H2 ideas from guidance: {outline_hint}
"""

    blog = chat_json(system_prompt=system, user_prompt=user, json_schema=schema, temperature=0.5, timeout_s=120)

    # Enforce title/slug consistency
    blog["title"] = title
    blog["slug"] = blog.get("slug") or _slugify(title)
    if not blog["slug"]:
        blog["slug"] = _slugify(keyword)

    return blog

