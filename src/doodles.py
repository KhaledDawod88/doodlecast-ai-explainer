"""Hand-drawn style icons built from the Canvas primitives."""
import math

INK = "#222222"


def _atom(c, x, y, s, col):
    for rot in (0, 60, 120):
        c.ellipse(x, y, s, s * 0.38, None, col, 3, rot)
    c.ellipse(x, y, s * 0.13, s * 0.13, col, col, 2)


def _gear(c, x, y, s, col):
    for k in range(8):
        a = math.radians(k * 45)
        c.line([(x + s * 0.7 * math.cos(a), y + s * 0.7 * math.sin(a)), (x + s * 1.0 * math.cos(a), y + s * 1.0 * math.sin(a))], col, 7)
    c.ellipse(x, y, s * 0.75, s * 0.75, None, col, 3)
    c.ellipse(x, y, s * 0.28, s * 0.28, None, col, 3)


def _doc(c, x, y, s, col):
    c.rrect(x - s * 0.7, y - s, s * 1.4, s * 2, 8, "#ffffff", col, 3)
    for i in range(4):
        c.line([(x - s * 0.42, y - s * 0.55 + i * s * 0.42), (x + s * (0.42 if i < 3 else 0.1), y - s * 0.55 + i * s * 0.42)], col, 3)


def _bulb(c, x, y, s, col):
    c.ellipse(x, y - s * 0.2, s * 0.7, s * 0.7, "#fff3b0", col, 3)
    c.rrect(x - s * 0.3, y + s * 0.45, s * 0.6, s * 0.45, 5, "#ffffff", col, 3)
    c.line([(x - s * 0.15, y + s * 0.1), (x, y - s * 0.2), (x + s * 0.15, y + s * 0.1)], col, 3)


def _chip(c, x, y, s, col):
    for k in range(-2, 3):
        c.line([(x + k * s * 0.3, y - s * 0.95), (x + k * s * 0.3, y - s * 0.6)], col, 3)
        c.line([(x + k * s * 0.3, y + s * 0.6), (x + k * s * 0.3, y + s * 0.95)], col, 3)
        c.line([(x - s * 0.95, y + k * s * 0.3), (x - s * 0.6, y + k * s * 0.3)], col, 3)
        c.line([(x + s * 0.6, y + k * s * 0.3), (x + s * 0.95, y + k * s * 0.3)], col, 3)
    c.rrect(x - s * 0.6, y - s * 0.6, s * 1.2, s * 1.2, 6, "#d6ecd2", col, 3)
    c.rrect(x - s * 0.25, y - s * 0.25, s * 0.5, s * 0.5, 3, None, col, 3)


def _chart(c, x, y, s, col):
    c.line([(x - s, y - s), (x - s, y + s), (x + s, y + s)], col, 3)
    for i, h in enumerate((0.5, 1.0, 1.5)):
        c.rrect(x - s * 0.6 + i * s * 0.6, y + s - s * h, s * 0.4, s * h, 3, ("#bcd7f2", "#f6c8b6", "#d6ecd2")[i], col, 3)


def _bolt(c, x, y, s, col):
    c.poly([(x + s * 0.2, y - s), (x - s * 0.6, y + s * 0.15), (x - s * 0.05, y + s * 0.15), (x - s * 0.25, y + s), (x + s * 0.6, y - s * 0.2), (x + s * 0.05, y - s * 0.2)], "#ffe58a", col, 3)


def _magnifier(c, x, y, s, col):
    c.ellipse(x - s * 0.15, y - s * 0.15, s * 0.65, s * 0.65, "#dcebfa", col, 3)
    c.line([(x + s * 0.35, y + s * 0.35), (x + s * 0.95, y + s * 0.95)], col, 7)


def _lock(c, x, y, s, col):
    c.line([(x - s * 0.4, y - s * 0.1), (x - s * 0.4, y - s * 0.6), (x, y - s * 0.95), (x + s * 0.4, y - s * 0.6), (x + s * 0.4, y - s * 0.1)], col, 4)
    c.rrect(x - s * 0.65, y - s * 0.1, s * 1.3, s * 1.0, 8, "#fbd99a", col, 3)
    c.ellipse(x, y + s * 0.3, s * 0.12, s * 0.12, col, col, 2)


ICONS = {"atom": _atom, "gear": _gear, "doc": _doc, "bulb": _bulb, "chip": _chip,
         "chart": _chart, "bolt": _bolt, "magnifier": _magnifier, "lock": _lock}
ORDER = ["atom", "chip", "doc", "bulb", "chart", "gear", "bolt", "magnifier"]


def icon(c, kind, x, y, s, col=INK):
    ICONS[kind](c, x, y, s, col)
