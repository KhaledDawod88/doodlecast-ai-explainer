# doodlecast-ai-explainer

Turns one fresh AI & Technology story into a hand-drawn sketch-note infographic (PNG + SVG) and a ~30 second vertical video with a free voice-over. Free to run, no API keys. By Khaled Dawod.

![style](samples/sample-infographic.svg)

## Two modes

| | Mode 1 (default) | Mode 2 (on demand) |
|---|---|---|
| Command | `python -m src.main` | `python -m src.main --topic "RAG"` or `--input notes.txt` |
| Subject | Finds a new item by itself | You provide it (required) |
| Sources | Official AI blogs, arXiv, GitHub releases | Wikipedia for a topic, or your own text |
| Output | Image + video + `facts.json` | Same, with your text tidied into short points |

If you pick on-demand with nothing to work on (`--mode custom` alone), the tool stops and tells you what to add.

## How mode 1 stays honest
1. Reads free RSS/Atom/arXiv feeds and keeps items from the last 14 days that are about AI.
2. Opens the item page and checks that it loads (HTTP 200) and that the title matches the feed.
3. Takes sentences straight from the source (no model rewrites them, so nothing is invented). Long ones are cut at a clause and end with a dot or "...".
4. Writes the source URL, publish date and check date on the image and in the video, and into `facts.json`.
5. Remembers used items in `.state/seen.json` so the next run picks something new.

## Quick start
```
pip install -r requirements.txt
sudo apt-get install ffmpeg        # or brew install ffmpeg
python -m src.main                 # mode 1
python -m src.main --topic "Retrieval-augmented generation"
python -m src.main --input samples/example-input-en.txt --source-url https://example.org
python -m src.main --input samples/example-input-ar.txt   # Arabic is detected: right-to-left, Arabic voice
python -m src.main --dry-run       # only find and verify the item
```
Outputs land in `out/`: `*.png`, `*.svg`, `*.mp4`, `*.facts.json` and one PNG per video scene.
Options: `--lang en|ar`, `--max-age-days N`, `--no-video`, `--voice NAME`, `--ignore-seen`.

## Language
English is the default in both modes. Mode 1 always runs in English because the sources are English and the tool does not translate (translation would risk changing facts). Mode 2 supports English and Arabic; it uses English unless your own text is Arabic or you pass `--lang ar`.

## GitHub Actions
`.github/workflows/build.yml` runs mode 1 every day, or on demand with a topic, and uploads the PNG, SVG and MP4 as a workflow artifact.

## Samples
`samples/` holds a real mode 1 SVG and facts file, plus two example input files. Videos are not stored in the repo; run the tool or download the workflow artifact.

## Known limits
- Points are extracted sentences, so some read as slightly abrupt. That is the price of no invented claims.
- The video uses 3 points; the image uses 4.
- Voice depends on the free edge-tts service being reachable.

MIT license. See SOURCES.md for fonts, feeds and licenses.
