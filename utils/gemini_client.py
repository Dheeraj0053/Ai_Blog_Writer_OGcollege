import base64
import os
from typing import Optional, Tuple

import requests


class GeminiError(RuntimeError):
    pass


def imagen_generate(
    *,
    prompt: str,
    width: int,
    height: int,
    timeout_s: int = 120,
) -> Tuple[bytes, str]:
    """
    Generates an image using Google's Generative Language API (Imagen via Gemini API).
    Returns (image_bytes, mime_type).

    Note: API shape has evolved; this implementation targets a common public shape:
    POST https://generativelanguage.googleapis.com/v1beta/models/{model}:generateImages?key=...
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise GeminiError("Missing GEMINI_API_KEY in environment.")

    model = os.getenv("GEMINI_IMAGE_MODEL", "imagen-3.0-generate-002")
    base_url = os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com")
    url = f"{base_url}/v1beta/models/{model}:generateImages"

    params = {"key": api_key}
    body = {
        "prompt": {"text": prompt},
        "imageConfig": {
            "aspectRatio": "ASPECT_RATIO_WIDE",
            "width": width,
            "height": height,
        },
    }

    try:
        r = requests.post(url, params=params, json=body, timeout=timeout_s)
    except requests.RequestException as e:
        raise GeminiError(f"Gemini request failed: {e}") from e

    if r.status_code >= 400:
        raise GeminiError(f"Gemini HTTP {r.status_code}: {r.text}")

    data = r.json()

    # Common response variants:
    # - { "generatedImages": [ { "image": { "imageBytes": "..." }, "mimeType": "image/png" } ] }
    # - { "images": [ { "bytesBase64Encoded": "...", "mimeType": "image/png" } ] }
    img_b64: Optional[str] = None
    mime: Optional[str] = None

    if isinstance(data, dict) and "generatedImages" in data and data["generatedImages"]:
        item = data["generatedImages"][0]
        mime = item.get("mimeType") or "image/png"
        img_b64 = (item.get("image") or {}).get("imageBytes")
    elif isinstance(data, dict) and "images" in data and data["images"]:
        item = data["images"][0]
        mime = item.get("mimeType") or "image/png"
        img_b64 = item.get("bytesBase64Encoded")

    if not img_b64:
        raise GeminiError(f"Unexpected Gemini response shape: {data}")

    try:
        return base64.b64decode(img_b64), (mime or "image/png")
    except Exception as e:
        raise GeminiError("Failed to decode image bytes from Gemini response.") from e

