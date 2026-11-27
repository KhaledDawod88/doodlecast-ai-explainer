"""Mode 1: find a fresh, verified AI/Technology item from free public feeds (no API keys)."""
import datetime as dt
import email.utils
import html
import json
import os
import re
import xml.etree.ElementTree as ET
import requests

UA = {"User-Agent": "doodlecast-ai-explainer/1.0 (+https://github.com/KhaledDawod88/doodlecast-ai-explainer)"}

# (publisher, kind, url).  Tier order = preference: official blogs, then papers, then releases.
SOURCES = [
    ("Hugging Face Blog", "blog", "https://huggingface.co/blog/feed.xml"),
    ("Google Research", "blog", "https://research.google/blog/rss/"),
    ("Google DeepMind", "blog", "https://deepmind.google/blog/rss.xml"),
    ("Google AI Blog", "blog", "https://blog.google/technology/ai/rss/"),
    ("OpenAI", "blog", "https://openai.com/news/rss.xml"),
    ("NVIDIA Blog", "blog", "https://blogs.nvidia.com/feed/"),
    ("AWS Machine Learning Blog", "blog", "https://aws.amazon.com/blogs/machine-learning/feed/"),
    ("arXiv cs.AI", "paper", "https://export.arxiv.org/api/query?search_query=cat:cs.AI&max_results=15&sortBy=submittedDate&sortOrder=descending"),
    ("Ollama releases", "release", "https://github.com/ollama/ollama/releases.atom"),
    ("llama.cpp releases", "release", "https://github.com/ggml-org/llama.cpp/releases.atom"),
    ("Transformers releases", "release", "https://github.com/huggingface/transformers/releases.atom"),
    ("vLLM releases", "release", "https://github.com/vllm-project/vllm/releases.atom"),
]
TIERS = ["blog", "paper", "release"]
AI_RE = re.compile(r"\b(ai|a\.i\.|llm|llms|model|models|agent|agents|agentic|neural|inference|training|gpu|gpus|transformer|diffusion|robot|robotics|reasoning|multimodal|open[- ]source|machine learning|deep learning|foundation|benchmark|chip|quantum|compute|copilot|gemini|gemma|claude|gpt|llama|vision|speech|data)\b", re.I)
SKIP_TITLE = re.compile(r"\b(hiring|job|careers?|engineer\b.*\bposition|webinar|sweepstakes)\b", re.I)


def today():
    return dt.datetime.now(dt.timezone.utc).date()


def parse_date(s):
    if not s:
        return None
    s = s.strip()
    try:
        d = email.utils.parsedate_to_datetime(s)
    except Exception:
        d = None
    if d is None:
        try:
            d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        except Exception:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return d.astimezone(dt.timezone.utc).date()


def strip_html(s):
    s = re.sub(r"(?is)<(script|style).*?</\1>", " ", s or "")
    s = re.sub(r"(?s)<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def _txt(el, *names):
    for n in names:
        for child in el:
            if child.tag.split("}")[-1] == n:
                if n == "link" and child.attrib.get("href"):
                    return child.attrib["href"]
                if child.text and child.text.strip():
                    return child.text.strip()
    return ""


def fetch_feed(publisher, kind, url):
    r = requests.get(url, headers=UA, timeout=25)
    r.raise_for_status()
    data = re.sub(rb' xmlns(:\w+)?="[^"]+"', b"", r.content)
    data = re.sub(rb"<(/?)[A-Za-z0-9]+:", rb"<\1", data)  # drop tag prefixes
    data = re.sub(rb" [A-Za-z0-9]+:([A-Za-z0-9]+=)", rb" \1", data)  # drop attr prefixes
    root = ET.fromstring(data)
    items = []
    for el in list(root.iter("item")) + list(root.iter("entry")):
        title = strip_html(_txt(el, "title"))
        link = _txt(el, "link", "id")
        date = parse_date(_txt(el, "pubDate", "published", "updated", "date"))
        raw = _txt(el, "description", "summary", "content", "encoded")
        if not (title and link and date):
            continue
        items.append({"title": title, "url": link, "published": date, "publisher": publisher,
                      "kind": kind, "raw": raw})
    return items


def page_text(url):
    """Return (status, page_title, [paragraphs], og_description)."""
    r = requests.get(url, headers=UA, timeout=25, allow_redirects=True)
    body = r.text if r.status_code == 200 else ""
    t = re.search(r"(?is)<title[^>]*>(.*?)</title>", body)
    og = re.search(r'(?is)<meta[^>]+(?:property|name)=["\'](?:og:description|description)["\'][^>]+content=["\'](.*?)["\']', body)
    paras = [strip_html(p) for p in re.findall(r"(?is)<p[^>]*>(.*?)</p>", body)]
    paras = [p for p in paras if len(p) > 70]
    return r.status_code, strip_html(t.group(1)) if t else "", paras[:8], strip_html(og.group(1)) if og else ""


def tokens(s):
    return {w for w in re.findall(r"[a-z0-9]{4,}", s.lower())}


def verify(item):
    """Fetch the source page: must load (HTTP 200) and the title must roughly match."""
    status, ptitle, paras, og = page_text(item["url"])
    ver = {"http_status": status, "checked_on": today().isoformat()}
    if status != 200:
        ver["ok"] = False
        return ver, [], ""
    a, b = tokens(item["title"]), tokens(ptitle)
    overlap = len(a & b) / max(1, len(a))
    ver["title_overlap"] = round(overlap, 2)
    ver["ok"] = overlap >= 0.4 or not b
    return ver, paras, og


def discover(max_age_days=14, seen=None, tiers=TIERS, log=print):
    seen = seen or set()
    cutoff = today() - dt.timedelta(days=max_age_days)
    from .content import sentences_from
    by_tier = {k: [] for k in TIERS}
    for pub, kind, url in SOURCES:
        if kind not in tiers:
            continue
        try:
            items = fetch_feed(pub, kind, url)
        except Exception as e:
            log(f"  skip {pub}: {type(e).__name__}")
            continue
        for it in items:
            if it["published"] >= cutoff and it["published"] <= today() and it["url"] not in seen and not SKIP_TITLE.search(it["title"]) and AI_RE.search(it["title"] + " " + it["raw"][:600]):
                by_tier[kind].append(it)
        log(f"  {pub}: {len(items)} items")
    for tier in tiers:
        for it in sorted(by_tier[tier], key=lambda x: x["published"], reverse=True):
            try:
                ver, paras, og = verify(it)
            except Exception as e:
                log(f"  verify failed {it['url']}: {type(e).__name__}")
                continue
            if not ver["ok"]:
                log(f"  rejected (verification): {it['title'][:60]}")
                continue
            sents = sentences_from(it["raw"], it["kind"])
            if len(sents) < 3:
                sents = sentences_from(" ".join([og] + paras), "blog")
            if len(sents) < 3:
                log(f"  rejected (too little text): {it['title'][:60]}")
                continue
            it["sentences"], it["verification"] = sents, ver
            it["published"] = it["published"].isoformat()
            return it
    return None


def load_seen(path):
    try:
        return set(json.load(open(path)))
    except Exception:
        return set()


def save_seen(path, seen):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(sorted(seen), open(path, "w"))
