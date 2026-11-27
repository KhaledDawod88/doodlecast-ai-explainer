"""doodlecast-ai-explainer CLI.

Default (no flags): MODE 1, find something new in AI & Technology and make an infographic + short video.
MODE 2 (--topic or --input): you supply the subject; the tool makes the same outputs and tidies the text.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
from . import discover, content, render_image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NEEDS_INPUT = """On-demand mode needs your input. Give it one of:
  --topic "Retrieval augmented generation"   (looked up on Wikipedia, sourced and dated)
  --input my_notes.txt                       (your own text: first line = title, the rest = the body)
Or run with no flags to let the tool find something new in AI & Technology by itself."""


def item_from_input(path, lang_arg):
    raw = open(path, encoding="utf-8").read().strip()
    if path.endswith(".json"):
        j = json.loads(raw)
        title, body = j["title"], " ".join(j.get("points", [])) or j.get("text", "")
    else:
        parts = raw.split("\n", 1)
        title, body = parts[0].lstrip("# ").strip(), parts[1] if len(parts) > 1 else ""
    return title, body, "Provided by Khaled Dawod", "user-provided text: " + os.path.basename(path), None


def item_from_topic(topic, lang):
    import requests
    host = "ar" if lang == "ar" else "en"
    r = requests.get(f"https://{host}.wikipedia.org/api/rest_v1/page/summary/" + requests.utils.quote(topic.replace(" ", "_")),
                     headers=discover.UA, timeout=25)
    if r.status_code != 200:
        sys.exit(f"Could not find a Wikipedia summary for '{topic}' (HTTP {r.status_code}). Try another wording or use --input.")
    j = r.json()
    return j["title"], j.get("extract", ""), "Wikipedia", j["content_urls"]["desktop"]["page"], j.get("description")


def build_item(args):
    today = discover.today().isoformat()
    if args.topic or args.input:
        lang = args.lang or ("ar" if re.search(r"[\u0600-\u06FF]", (args.topic or "") + (open(args.input, encoding="utf-8").read(400) if args.input else "")) else "en")
        if args.input:
            title, body, pub, url, _ = item_from_input(args.input, lang)
            url = args.source_url or "https://github.com/KhaledDawod88/doodlecast-ai-explainer"
            src_note = "user-provided"
        else:
            title, body, pub, url, _ = item_from_topic(args.topic, lang)
            src_note = "wikipedia"
        sents = content.sentences_from(body, "custom", want=4)
        if len(sents) < 2:
            sys.exit("Not enough text to build an explainer (need at least 2 full sentences).")
        return {"title": title, "url": url, "published": today, "publisher": pub, "kind": "custom", "lang": lang,
                "points": sents, "mode": "on-demand",
                "verification": {"checked_on": today, "source_type": src_note, "ok": True}}
    print("Mode 1: looking for something new in AI & Technology...")
    seen_path = os.path.join(ROOT, ".state", "seen.json")
    seen = set() if args.ignore_seen else discover.load_seen(seen_path)
    it = discover.discover(args.max_age_days, seen)
    if not it:
        sys.exit("No fresh verified item found right now. Try --max-age-days 30 or run again later.")
    it["points"], it["lang"], it["mode"] = it.pop("sentences"), "en", "auto"
    it.pop("raw", None)
    if not args.dry_run:
        seen.add(it["url"])
        discover.save_seen(seen_path, seen)
    return it


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sketchnote", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", choices=["auto", "custom"], help="auto = find news itself (default); custom = on-demand, needs --topic or --input")
    ap.add_argument("--topic", help="on-demand: a topic to explain (sourced from Wikipedia)")
    ap.add_argument("--input", help="on-demand: a .txt/.json file with your own text")
    ap.add_argument("--source-url", help="on-demand with --input: URL to credit as the source")
    ap.add_argument("--lang", choices=["en", "ar"], help="output language (auto-detected for on-demand input)")
    ap.add_argument("--out", default=os.path.join(ROOT, "out"))
    ap.add_argument("--max-age-days", type=int, default=14)
    ap.add_argument("--ignore-seen", action="store_true", help="allow an item that was already used")
    ap.add_argument("--no-video", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="find and verify the item, print it, make nothing")
    ap.add_argument("--voice", help="edge-tts voice name (default: en-US-AriaNeural / ar-EG-SalmaNeural)")
    a = ap.parse_args(argv)
    if a.mode == "custom" and not (a.topic or a.input):
        sys.exit(NEEDS_INPUT)
    item = build_item(a)
    item["icon_seed"] = sum(map(ord, item["title"])) % 8
    item["keywords"] = content.keywords(item["title"], item["points"])
    print(f"Item: {item['title']}\n  {item['publisher']} | {item['published']} | {item['url']}")
    if a.dry_run:
        print(json.dumps(item, ensure_ascii=False, indent=2, default=str))
        return
    os.makedirs(a.out, exist_ok=True)
    stem = re.sub(r"[^a-z0-9]+", "-", item["title"].lower()).strip("-")[:40] or "item"
    stem = f"{dt.date.today().isoformat()}-{stem}" if item["lang"] == "en" else dt.date.today().isoformat() + "-explainer"
    png, svg = f"{a.out}/{stem}.png", f"{a.out}/{stem}.svg"
    render_image.render(item, png, svg)
    json.dump({k: v for k, v in item.items()}, open(f"{a.out}/{stem}.facts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2, default=str)
    print("image:", png)
    if not a.no_video:
        from . import render_video
        mp4 = f"{a.out}/{stem}.mp4"
        mids, total = render_video.render(item, mp4, a.voice)
        for i, m in enumerate(mids):
            m.save(f"{a.out}/{stem}-scene{i}.png")
        print(f"video: {mp4} ({total:.1f}s)")


if __name__ == "__main__":
    main()
