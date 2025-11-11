import io
import requests
from typing import Optional, Tuple

try:
    from PIL import Image
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False


def fetch_thumbnail_image(url: str, max_size: Tuple[int, int] = (160, 90)) -> Optional["Image.Image"]:
    if not PIL_AVAILABLE or not url:
        return None
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        img = Image.open(io.BytesIO(resp.content))
        img.thumbnail(max_size)
        return img
    except Exception:
        return None
