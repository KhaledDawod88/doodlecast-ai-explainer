"""Tiny drawing layer that renders the same hand-drawn shapes to PNG (Pillow) and SVG."""
import math
import random
from xml.sax.saxutils import escape
from PIL import Image, ImageDraw
from . import fonts


def hexrgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


class Canvas:
    def __init__(self, w, h, lang="en", bg=None, scale=2, seed=7):
        self.w, self.h, self.S, self.lang = w, h, scale, lang
        self.rng = random.Random(seed)
        fill = hexrgb(bg) + (255,) if bg else (0, 0, 0, 0)
        self.img = Image.new("RGBA", (w * scale, h * scale), fill)
        self.d = ImageDraw.Draw(self.img)
        self.svg_parts = []
        self.bg = bg

    # ---- geometry helpers
    def rough(self, pts, amp=1.3, step=26):
        out = []
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
            for k in range(n):
                t = k / n
                out.append((x0 + (x1 - x0) * t + self.rng.uniform(-amp, amp),
                            y0 + (y1 - y0) * t + self.rng.uniform(-amp, amp)))
        out.append(pts[-1])
        return out

    def _sc(self, pts):
        return [(x * self.S, y * self.S) for x, y in pts]

    def line(self, pts, color="#222222", width=3, dash=None, rough=True):
        p = self.rough(pts) if rough else list(pts)
        col = hexrgb(color)
        w = max(1, int(width * self.S))
        sp = self._sc(p)
        if dash:
            on, off = dash[0] * self.S, dash[1] * self.S
            for i in range(len(sp) - 1):
                (x0, y0), (x1, y1) = sp[i], sp[i + 1]
                L = math.hypot(x1 - x0, y1 - y0) or 1
                pos = 0
                while pos < L:
                    e = min(L, pos + on)
                    self.d.line([(x0 + (x1 - x0) * pos / L, y0 + (y1 - y0) * pos / L),
                                 (x0 + (x1 - x0) * e / L, y0 + (y1 - y0) * e / L)], fill=col, width=w)
                    pos += on + off
        else:
            self.d.line(sp, fill=col, width=w, joint="curve")
            r = w / 2
            for (x, y) in (sp[0], sp[-1]):
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=col)
        da = f' stroke-dasharray="{dash[0]} {dash[1]}"' if dash else ""
        self.svg_parts.append(
            f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in p)}" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"{da}/>')

    def poly(self, pts, fill=None, stroke="#222222", width=3, dash=None):
        p = self.rough(pts + [pts[0]], amp=1.0)
        if fill:
            self.d.polygon(self._sc(p), fill=hexrgb(fill))
        sw = width if stroke else 0
        if stroke:
            old = len(self.svg_parts)
            self.line(pts + [pts[0]], stroke, width, dash)
            self.svg_parts.pop()  # replaced below by one path
        da = f' stroke-dasharray="{dash[0]} {dash[1]}"' if dash and stroke else ""
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        self.svg_parts.append(
            f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in p)}" fill="{fill or "none"}"{st}'
            f' stroke-linejoin="round"{da}/>')

    def rrect(self, x, y, w, h, r=16, fill=None, stroke="#222222", width=3, dash=None):
        pts = []
        for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
            for k in range(7):
                a = math.radians(a0 + k * 15)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        self.poly(pts, fill, stroke, width, dash)

    def ellipse(self, cx, cy, rx, ry, fill=None, stroke="#222222", width=3, rot=0):
        pts = []
        for k in range(36):
            a = 2 * math.pi * k / 36
            ex, ey = rx * math.cos(a), ry * math.sin(a)
            c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
            pts.append((cx + ex * c - ey * s, cy + ex * s + ey * c))
        self.poly(pts, fill, stroke, width)

    def arrow(self, pts, color="#222222", width=4, head=16):
        self.line(pts, color, width)
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        a = math.atan2(y1 - y0, x1 - x0)
        for da in (2.6, -2.6):
            self.line([(x1, y1), (x1 + head * math.cos(a + da), y1 + head * math.sin(a + da))], color, width, rough=False)

    # ---- text
    def font(self, role, size):
        return fonts.get(self.lang, role, int(size * self.S))

    def _kw(self):
        return {"direction": "rtl", "language": "ar"} if self.lang == "ar" else {}

    def measure(self, s, role, size):
        return self.font(role, size).getlength(s, **self._kw()) / self.S

    def wrap(self, s, role, size, maxw):
        words, lines, cur = s.split(), [], ""
        for wd in words:
            t = (cur + " " + wd).strip()
            if self.measure(t, role, size) <= maxw or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def text(self, x, y, s, role="body", size=32, fill="#1e1e1e", anchor="m"):
        f = self.font(role, size)
        self.d.text((x * self.S, y * self.S), s, font=f, fill=hexrgb(fill), anchor=anchor + "s", **self._kw())
        anc = {"l": "start", "m": "middle", "r": "end"}[anchor]
        rtl = ' direction="rtl" unicode-bidi="embed"' if self.lang == "ar" else ""
        self.svg_parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anc}" font-size="{size}" fill="{fill}" '
            f'font-family="\'{fonts.family(self.lang, role)}\', cursive, sans-serif" font-weight="700"{rtl}>{escape(s)}</text>')

    def paragraph(self, cx, y, s, role, size, maxw, fill="#1e1e1e", lh=1.15, max_lines=99, anchor="m", x=None):
        lines = self.wrap(s, role, size, maxw)[:max_lines]
        for i, ln in enumerate(lines):
            self.text(cx if x is None else x, y + i * size * lh, ln, role, size, fill, anchor)
        return y + len(lines) * size * lh

    # ---- output
    def image(self):
        return self.img.resize((self.w, self.h), Image.LANCZOS)

    def to_svg(self):
        bg = f'<rect width="{self.w}" height="{self.h}" fill="{self.bg}"/>' if self.bg else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}">'
                f'{bg}\n' + "\n".join(self.svg_parts) + "\n</svg>\n")
