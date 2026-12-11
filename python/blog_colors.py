"""
python/blog_colors.py
Thumbnail → dark palette color helpers for blog cards.
"""

from io import BytesIO
import requests
from PIL import Image

FALLBACK_TEAL = "#083749"

def get_dark_palette_color(image_url: str, fallback: str = FALLBACK_TEAL) -> str:
    if not image_url:
        return fallback
    try:
        resp = requests.get(image_url, timeout=8)
        resp.raise_for_status()
        img = Image.open(BytesIO(resp.content)).convert("RGB")
        img.thumbnail((120, 120))

        colors = img.getcolors(maxcolors=10000)
        if not colors:
            return fallback

        def brightness(c):
            r, g, b = c
            return (r * 299 + g * 587 + b * 114) / 1000

        def saturation(c):
            r, g, b = [x / 255 for x in c]
            mx, mn = max(r, g, b), min(r, g, b)
            return 0 if mx == 0 else (mx - mn) / mx

        # Prefer colors that are dark but still have some saturation
        candidates = []
        for count, color in colors:
            b = brightness(color)
            s = saturation(color)
            if 30 < b < 130 and s > 0.15:          # not black, not too bright, a bit of color
                candidates.append((count, color, b, s))

        if candidates:
            # highest count among the good ones
            candidates.sort(key=lambda x: x[0], reverse=True)
            _, (r, g, b), _, _ = candidates[0]
            return f"#{r:02x}{g:02x}{b:02x}"

        # Fallback: darken the most frequent non-black color
        colors.sort(key=lambda x: x[0], reverse=True)
        for count, color in colors:
            if brightness(color) > 20:
                r, g, b = color
                r, g, b = int(r * 0.4), int(g * 0.4), int(b * 0.4)
                return f"#{r:02x}{g:02x}{b:02x}"

        return fallback
    except Exception as e:
        print(f"Color extract failed for {image_url}: {e}")
        return fallback