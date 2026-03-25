from typing import Tuple

from utils.gemini_client import imagen_generate


def generate_image_bytes(*, image_prompt: str, width: int = 1200, height: int = 565) -> Tuple[bytes, str]:
    image_prompt = (image_prompt or "").strip()
    if not image_prompt:
        raise ValueError("Gemini image prompt is required.")

    return imagen_generate(prompt=image_prompt, width=width, height=height)

