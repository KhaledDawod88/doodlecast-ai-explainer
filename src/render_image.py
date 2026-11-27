"""Sketch-note infographic (PNG + SVG) in the hand-drawn style of the reference."""
from urllib.parse import urlparse
from .canvas import Canvas
from .doodles import icon, ORDER
from .content import keywords, short_title
from .strings import STR

PAPER = "#FBF8F1"
INK = "#222222"
PASTEL = ["#DFF0DA", "#DCEBFA", "#FCE3D2", "#EFE0F5"]
STROKE = ["#4f8a43", "#3b6ea5", "#c9782f", "#8a5aa8"]


def pill(c, cx, y, text, size, fill, stroke, padx=34, h=58):
    w = c.measure(text, "body", size) + padx * 2
    c.rrect(cx - w / 2, y, w, h, h / 2.2, fill, stroke, 3)
    c.text(cx, y + h * 0.7, text, "body", size, INK)
    return w


def banner_label(item, lang):
    s = STR[lang]
    return s[item["kind"]] + (" " + item["publisher"].upper() if item["kind"] == "blog" else "") if lang == "en" else \
        (s[item["kind"]] + (" " + item["publisher"] if item["kind"] == "blog" else ""))


def render(item, path_png, path_svg):
    lang, s = item["lang"], STR[item["lang"]]
    c = Canvas(1080, 1350, lang=lang, bg=PAPER)
    title = short_title(item["title"], 70)
    tsize = 84 if lang == "en" else 68
    lines = c.wrap(title.upper() if lang == "en" else title, "title", tsize, 960)[:3]
    while len(lines) > 2 and tsize > 56:
        tsize -= 6
        lines = c.wrap(title.upper() if lang == "en" else title, "title", tsize, 960)[:3]
    y = 90
    for ln in lines:
        c.text(540, y + tsize * 0.8, ln, "title", tsize, INK)
        y += tsize * 0.98
    y += 20
    pill(c, 540, y, banner_label(item, lang) + "  " + item["published"], 34, "#DCEBFA", "#3b6ea5")
    y += 58 + 36
    # chips
    kws = item.get("keywords") or keywords(item["title"], item["points"])
    if kws:
      cw, gap = 300, 30
      x0 = (1080 - (3 * cw + 2 * gap)) / 2
      for i, k in enumerate(kws[:3]):
          x = x0 + i * (cw + gap)
          c.rrect(x, y, cw, 92, 22, PASTEL[i], STROKE[i], 3, dash=(9, 6))
          icon(c, ORDER[(i * 3 + item.get("icon_seed", 0)) % len(ORDER)], x + 52, y + 46, 26, STROKE[i])
          c.text(x + 105 if lang == "en" else x + cw - 105, y + 62, k, "body", 38, INK, "l" if lang == "en" else "r")
      y += 92 + 50
    # step cards 2x2
    pts = item["points"][:4]
    cardw, cardh, gx, gy = 470, 300, 80, 70
    xs = [(1080 - 2 * cardw - gx) / 2, (1080 - 2 * cardw - gx) / 2 + cardw + gx]
    if lang == "ar":
        xs = xs[::-1]
    pos = []
    for i, p in enumerate(pts):
        col, row = i % 2, i // 2
        x, yy = xs[col], y + row * (cardh + gy)
        pos.append((x, yy))
        c.rrect(x, yy, cardw, cardh, 20, PASTEL[i % 4], STROKE[i % 4], 3)
        c.ellipse(x + 44, yy + 44, 26, 26, "#ffffff", STROKE[i % 4], 3)
        c.text(x + 44, yy + 56, str(i + 1), "body", 38, INK)
        icon(c, ORDER[(i * 2 + 1 + item.get("icon_seed", 0)) % len(ORDER)], x + cardw - 52, yy + 46, 28, STROKE[i % 4])
        c.paragraph(x + cardw / 2, yy + 120, p, "body", 38, cardw - 50, INK, 1.12, 6)
    # arrows between cards
    if len(pts) >= 2:
        (xa, ya), (xb, yb) = pos[0], pos[1]
        if lang == "en":
            c.arrow([(xa + cardw + 8, ya + cardh / 2), (xb - 8, yb + cardh / 2)], INK)
        else:
            c.arrow([(xa - 8, ya + cardh / 2), (xb + cardw + 8, yb + cardh / 2)], INK)
    if len(pts) >= 3:
        (xb, yb), (xc, yc) = pos[1], pos[2]
        mid = y + cardh + gy / 2
        c.arrow([(xb + cardw / 2, yb + cardh + 6), (xb + cardw / 2, mid), (xc + cardw / 2, mid), (xc + cardw / 2, yc - 8)], INK)
    if len(pts) >= 4:
        (xc, yc), (xd, yd) = pos[2], pos[3]
        if lang == "en":
            c.arrow([(xc + cardw + 8, yc + cardh / 2), (xd - 8, yd + cardh / 2)], INK)
        else:
            c.arrow([(xc - 8, yc + cardh / 2), (xd + cardw + 8, yd + cardh / 2)], INK)
    y = y + 2 * cardh + gy + 40
    # source footer
    dom = urlparse(item["url"]).netloc.replace("www.", "")
    path = urlparse(item["url"]).path.rstrip("/")
    short = (dom + path)[:58] + ("\u2026" if len(dom + path) > 58 else "")
    c.rrect(60, y, 960, 66, 22, "#DFF0DA", "#4f8a43", 3)
    c.text(540, y + 45, f"{s['source']}: {short}", "body", 33, INK)
    c.text(540, y + 112, f"{s['published']} {item['published']}  \u00b7  {s['checked']} {item['verification']['checked_on']}", "body", 30, "#555555")
    c.text(540, y + 156, f"{s['by']} Khaled Dawod", "body", 34, "#3b6ea5")
    c.image().convert("RGB").save(path_png)
    open(path_svg, "w", encoding="utf-8").write(c.to_svg())
    return c
