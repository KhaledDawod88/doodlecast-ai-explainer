"""~30 s vertical video (1080x1920): hand-drawn text reveal over paper, free TTS voice-over."""
import os
import subprocess
import tempfile
from urllib.parse import urlparse
from PIL import Image
from .canvas import Canvas, hexrgb
from .doodles import icon, ORDER
from .content import short_title
from .render_image import PAPER, INK, PASTEL, STROKE, banner_label
from .strings import STR, VOICE
from . import tts

W, H, FPS = 1080, 1920, 20


def layer(item, fn):
    c = Canvas(W, H, lang=item["lang"], bg=None)
    fn(c)
    img = c.image()
    return img, img.getbbox()


def lines_layers(item, text, role, size, cx, y, maxw, fill, start, step=0.45, dur=0.7, max_lines=7, lh=1.15):
    probe = Canvas(W, H, lang=item["lang"], bg=None, scale=1)
    lines = probe.wrap(text, role, size, maxw)[:max_lines]
    els = []
    for i, ln in enumerate(lines):
        def f(c, ln=ln, i=i):
            c.text(cx, y + i * size * lh, ln, role, size, fill)
        img, bb = layer(item, f)
        if bb:
            els.append({"img": img, "bbox": bb, "start": start + i * step, "dur": dur})
    return els, y + len(lines) * size * lh


def shape(item, fn, start, dur=0.5):
    img, bb = layer(item, fn)
    return {"img": img, "bbox": bb, "start": start, "dur": dur}


def header(item, idx):
    lang = item["lang"]
    def f(c):
        w = c.measure(banner_label(item, lang), "body", 44) + 70
        c.rrect(540 - w / 2, 110, w, 76, 34, "#DCEBFA", "#3b6ea5", 3)
        c.text(540, 164, banner_label(item, lang), "body", 44, INK)
        c.paragraph(540, 260, short_title(item["title"], 70), "title", 60 if lang == "en" else 52, 940, INK, 1.1, 3)
    return shape(item, f, 0, 0.01)


def footer(item, i, n):
    def f(c):
        for k in range(n):
            col = "#c9382f" if k == i else "#bbbbbb"
            c.ellipse(540 + (k - (n - 1) / 2) * 56, 1610, 13, 13, col, col, 2)
        c.text(540, 1800, f"{STR[item['lang']]['by']} Khaled Dawod", "body", 46, "#3b6ea5")
    return shape(item, f, 0, 0.01)


def build_scenes(item):
    lang, s = item["lang"], STR[item["lang"]]
    pts = item["points"][:3]  # 3 points keeps the video near 30 s
    n = len(pts) + 2
    scenes = []
    # --- hook
    hook_pre = s["hook"][item["kind"]].format(pub=item["publisher"])
    ttl = short_title(item["title"], 60)
    lab = banner_label(item, lang)
    probe = Canvas(W, H, lang=lang, bg=None, scale=1)
    pw = probe.measure(lab, "body", 50) + 80
    els = [shape(item, lambda c: (c.rrect(540 - pw / 2, 250, pw, 90, 40, "#fde3a7", "#c9782f", 3),
                                  c.text(540, 312, lab, "body", 50, INK)), 0.0),
           shape(item, lambda c: icon(c, ORDER[item.get("icon_seed", 0) % len(ORDER)], 540, 590, 130, STROKE[1]), 0.3, 0.8)]
    e, y = lines_layers(item, hook_pre, "body", 84, 540, 860, 940, "#c9382f", 0.8, 0.3)
    els += e
    e, y = lines_layers(item, ttl.upper() if lang == "en" else ttl, "title", 100 if lang == "en" else 84, 540, y + 30, 980, INK, 1.4, 0.5, 0.7, 7, 1.0)
    els += e
    els.append(footer(item, 0, n))
    scenes.append({"text": f"{hook_pre} {ttl}", "els": els, "min": 4.0})
    # --- points
    for i, p in enumerate(pts):
        col = STROKE[i % 4]
        els = [header(item, i)]
        els.append(shape(item, lambda c, i=i: c.rrect(70, 520, 940, 940, 36, PASTEL[i % 4], STROKE[i % 4], 4), 0.1, 0.5))
        els.append(shape(item, lambda c, i=i: (c.ellipse(170, 640, 56, 56, "#ffffff", STROKE[i % 4], 4),
                                               c.text(170, 664, str(i + 1), "body", 80, INK)), 0.3, 0.4))
        els.append(shape(item, lambda c, i=i: icon(c, ORDER[(i * 2 + 1 + item.get("icon_seed", 0)) % len(ORDER)], 880, 640, 70, STROKE[i % 4]), 0.5, 0.7))
        fs = 92 if lang == "en" else 70
        nl = len(Canvas(W, H, lang=lang, bg=None, scale=1).wrap(p, "body", fs, 840))
        ytxt = 520 + (940 - nl * fs * 1.2) / 2 + fs * 0.9
        e, _ = lines_layers(item, p, "body", fs, 540, max(ytxt, 800), 840, INK, 0.9, 0.5, 0.7, 9, 1.2)
        els += e
        els.append(footer(item, i + 1, n))
        scenes.append({"text": p, "els": els, "min": 4.0})
    # --- outro
    dom = urlparse(item["url"]).netloc.replace("www.", "")
    els = [header(item, 0)]
    els.append(shape(item, lambda c: icon(c, "lock", 540, 640, 120, "#4f8a43"), 0.2, 0.7))
    els.append(shape(item, lambda c: (c.rrect(130, 860, 820, 110, 40, "#DFF0DA", "#4f8a43", 4),
                                      c.text(540, 935, f"{s['source']}: {dom}", "body", 56, INK)), 0.6, 0.7))
    els.append(shape(item, lambda c: (c.text(540, 1100, f"{s['published']} {item['published']}", "body", 56, INK),
                                      c.text(540, 1180, f"{s['checked']} {item['verification']['checked_on']}", "body", 50, "#555555")), 1.3, 0.7))
    els.append(footer(item, n - 1, n))
    scenes.append({"text": s["outro"].format(pub=item["publisher"], date=item["published"]), "els": els, "min": 4.0})
    return scenes


def ease(p):
    return 1 - (1 - p) ** 3


def frame(bg, scene, t, rtl):
    base = bg.copy()
    for el in scene["els"]:
        p = (t - el["start"]) / el["dur"]
        if p <= 0:
            continue
        x0, y0, x1, y1 = el["bbox"]
        w = max(1, int((x1 - x0) * ease(min(1.0, p))))
        box = (x1 - w, y0, x1, y1) if rtl else (x0, y0, x0 + w, y1)
        base.alpha_composite(el["img"].crop(box), dest=(box[0], box[1]))
    return base


def render(item, out_mp4, voice=None, rate="+12%", log=print):
    lang = item["lang"]
    scenes = build_scenes(item)
    tmp = tempfile.mkdtemp(prefix="sketch_")
    lines = tts.synth([sc["text"] for sc in scenes], voice or VOICE[lang], rate, tmp)
    for i, sc in enumerate(scenes):
        a = tts.duration(lines[i]) if lines else 0
        last = max((e["start"] + e["dur"]) for e in sc["els"])
        sc["dur"] = max(sc["min"], a + 0.6, last + 0.5)
    total = sum(sc["dur"] for sc in scenes)
    log(f"  video length {total:.1f}s over {len(scenes)} scenes")
    # audio
    parts = []
    for i, sc in enumerate(scenes):
        wav = f"{tmp}/s{i}.wav"
        if lines:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", lines[i], "-af", f"adelay=300|300,apad=whole_dur={sc['dur']}",
                            "-ar", "24000", "-ac", "1", wav], check=True)
        else:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(sc["dur"]), wav], check=True)
        parts.append(wav)
    with open(f"{tmp}/list.txt", "w") as f:
        f.write("\n".join(f"file '{p}'" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt", "-c", "copy", f"{tmp}/audio.wav"], check=True)
    # video
    bg = Image.new("RGBA", (W, H), hexrgb(PAPER) + (255,))
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", f"{tmp}/audio.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out_mp4],
                           stdin=subprocess.PIPE)
    mids = []
    for sc in scenes:
        nf = int(round(sc["dur"] * FPS))
        settle = max(e["start"] + e["dur"] for e in sc["els"])
        final = None
        for k in range(nf):
            t = k / FPS
            if t > settle and final is not None:
                enc.stdin.write(final)
                continue
            fr = frame(bg, sc, t, lang == "ar").convert("RGB")
            if t == 0:
                pass
            b = fr.tobytes()
            if t > settle:
                final = b
            enc.stdin.write(b)
        mids.append(frame(bg, sc, settle + 0.1, lang == "ar").convert("RGB"))
    enc.stdin.close()
    enc.wait()
    return mids, total
