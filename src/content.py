"""Turn source text into short, honest, extractive points (no AI model, nothing invented)."""
import re
from collections import Counter

BAD = re.compile(r"(subscribe|cookie|newsletter|click here|read more|sign up|appeared first on|all rights reserved|follow us|share this|full changelog|blog post by|search models|on hugging face)", re.I)
STOP = set("""this that with from have been will your their they them there which about into over than then also more most such
 using used uses make made like just only some what when where while would could should these those each other many much very
 including based across within through between after before being does doing introducing introduces announcing announced here ours ourselves our you can are for and the not but its was were has had how why who new""".split())


def clean_md(s):
    s = re.sub(r"```.*?```", " ", s, flags=re.S)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"https?://\S+", " ", s)
    s = re.sub(r"(#\d+|@\w+|\bby \w+ in\b)", " ", s)
    s = re.sub(r"[*_`>#]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def split_sentences(text):
    text = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r"(?<=[.!?\u061f])\s+(?=[A-Z\u0600-\u06FF0-9\"'(])", text)
    return [p.strip() for p in parts if p.strip()]


def shorten(s, limit=125):
    s = s.strip().rstrip(".")
    s = s.rstrip(". ")
    if len(s) <= limit:
        return s + "."
    cut = s[:limit]
    for sep in ("; ", ", ", " - ", " \u2013 ", ": ", " and ", " which ", " while "):
        i = cut.rfind(sep)
        if i > limit * 0.55:
            return cut[:i].rstrip(",;:") + "."
    return cut[:cut.rfind(" ")].rstrip(",;:") + "\u2026"


def sentences_from(raw, kind="blog", want=4):
    from .discover import strip_html
    text = strip_html(raw or "")
    text = re.sub(r"\[\s*(\u2026|\.\.\.)\s*\]", "", text)
    if kind == "release":
        text = clean_md(re.sub(r"(?m)^\s*[-*]\s+", ". ", text))
    out = []
    for s in split_sentences(text):
        s = re.sub(r"\s+", " ", s).strip()
        if len(s.split()) < 6 or BAD.search(s) or len(s) > 400:
            continue
        s = shorten(s)
        if s not in out:
            out.append(s)
    return out[:want]


def keywords(title, sents, n=3):
    words = re.findall(r"[A-Za-z][A-Za-z0-9\-\.]{3,}", " ".join([title, title] + sents))
    cnt = Counter(w.strip(".-") for w in words if w.lower().strip(".-") not in STOP)
    seen, out = set(), []
    for w, _ in sorted(cnt.items(), key=lambda kv: (-kv[1], -len(kv[0]))):
        if w.lower() not in seen and len(w) <= 14:
            seen.add(w.lower())
            out.append(w)
        if len(out) == n:
            break
    return out


def short_title(t, limit=64):
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) <= limit:
        return t
    cut = t[:limit]
    return cut[:cut.rfind(" ")].rstrip(",:;-") + "\u2026"


def detect_lang(text):
    ar = len(re.findall(r"[\u0600-\u06FF]", text))
    return "ar" if ar > 0.3 * max(1, len(re.findall(r"\w", text))) else "en"
