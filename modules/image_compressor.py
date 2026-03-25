import io
import os
from typing import Tuple

from PIL import Image


def compress_image_to_jpeg_under_size(
    *,
    image_bytes: bytes,
    input_mime: str,
    output_path: str,
    max_bytes: int,
    target_size: Tuple[int, int] = (1200, 565),
) -> None:
    """
    Converts any input image to JPEG, resizes/crops to target_size (cover),
    and iteratively reduces quality until under max_bytes.
    """
    if not image_bytes:
        raise ValueError("image_bytes is empty.")
    if max_bytes <= 0:
        raise ValueError("max_bytes must be > 0.")

    img = Image.open(io.BytesIO(image_bytes))
    img = img.convert("RGB")

    target_w, target_h = target_size
    src_w, src_h = img.size
    if src_w <= 0 or src_h <= 0:
        raise ValueError("Invalid image dimensions.")

    # "cover" resize + center crop to match exact banner size.
    scale = max(target_w / src_w, target_h / src_h)
    new_size = (int(src_w * scale), int(src_h * scale))
    img = img.resize(new_size, Image.LANCZOS)

    left = max(0, (img.width - target_w) // 2)
    top = max(0, (img.height - target_h) // 2)
    img = img.crop((left, top, left + target_w, top + target_h))

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    # Try a descending set of qualities.
    qualities = list(range(85, 34, -5))
    best_bytes = None
    for q in qualities:
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=q, optimize=True, progressive=True)
        data = buf.getvalue()
        best_bytes = data
        if len(data) <= max_bytes:
            break

    # Last resort: slightly downscale if still too big.
    if best_bytes is not None and len(best_bytes) > max_bytes:
        shrink = 0.95
        tmp = img
        for _ in range(10):
            w = max(1, int(tmp.width * shrink))
            h = max(1, int(tmp.height * shrink))
            tmp = tmp.resize((w, h), Image.LANCZOS)
            buf = io.BytesIO()
            tmp.save(buf, format="JPEG", quality=40, optimize=True, progressive=True)
            data = buf.getvalue()
            best_bytes = data
            if len(data) <= max_bytes:
                break

    with open(output_path, "wb") as f:
        f.write(best_bytes or b"")

