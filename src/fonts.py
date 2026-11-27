"""Font loading. Fonts are OFL-licensed and downloaded on first run (see SOURCES.md)."""
import os
import requests
from PIL import ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(ROOT, "assets", "fonts")
BASE = "https://github.com/google/fonts/raw/main/ofl/"
FILES = {
    "Caveat.ttf": BASE + "caveat/Caveat%5Bwght%5D.ttf",
    "ArefRuqaa-Bold.ttf": BASE + "arefruqaa/ArefRuqaa-Bold.ttf",
    "Tajawal-Bold.ttf": BASE + "tajawal/Tajawal-Bold.ttf",
}
FAMILY = {  # (latin/arabic, role) -> (file, svg family)
    ("en", "title"): ("Caveat.ttf", "Caveat"),
    ("en", "body"): ("Caveat.ttf", "Caveat"),
    ("ar", "title"): ("ArefRuqaa-Bold.ttf", "Aref Ruqaa"),
    ("ar", "body"): ("Tajawal-Bold.ttf", "Tajawal"),
}
_cache = {}


def ensure_fonts():
    os.makedirs(FONT_DIR, exist_ok=True)
    for name, url in FILES.items():
        path = os.path.join(FONT_DIR, name)
        if not os.path.exists(path) or os.path.getsize(path) < 10000:
            print(f"downloading font {name}")
            r = requests.get(url, timeout=60)
            r.raise_for_status()
            with open(path, "wb") as f:
                f.write(r.content)


def get(lang, role, size):
    key = (lang, role, size)
    if key not in _cache:
        ensure_fonts()
        fname, _ = FAMILY[(lang, role)]
        f = ImageFont.truetype(os.path.join(FONT_DIR, fname), size)
        if fname == "Caveat.ttf":
            try:
                f.set_variation_by_axes([700])
            except Exception:
                pass
        _cache[key] = f
    return _cache[key]


def family(lang, role):
    return FAMILY[(lang, role)][1]
