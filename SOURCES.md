# Sources and licenses

Nothing here needs an API key or a paid account.

## Content (mode 1, fetched at run time)
Every run records the exact source URL, publication date and check date in `<name>.facts.json`.
Only text taken from the source is used (extractive). Nothing is generated or translated by a model.

| Feed | Kind |
|---|---|
| https://huggingface.co/blog/feed.xml | official blog |
| https://research.google/blog/rss/ | official blog |
| https://deepmind.google/blog/rss.xml | official blog |
| https://blog.google/technology/ai/rss/ | official blog |
| https://openai.com/news/rss.xml | official blog |
| https://blogs.nvidia.com/feed/ | official blog |
| https://aws.amazon.com/blogs/machine-learning/feed/ | official blog |
| https://export.arxiv.org/api/query | arXiv API (papers, fallback) |
| GitHub releases.atom of ollama, llama.cpp, transformers, vLLM | releases (fallback) |

The tool shows short quotes plus the link and credits the publisher on the image and in the video. Check each publisher's terms before reposting commercially.

## Content (mode 2)
- `--topic`: Wikipedia REST summary (text under CC BY-SA 4.0, https://en.wikipedia.org). The page URL is shown as the source.
- `--input`: your own text. It is labeled "Provided by Khaled Dawod".

## Fonts (SIL Open Font License 1.1, downloaded on first run from github.com/google/fonts)
- Caveat, Copyright 2014 The Caveat Project Authors
- Aref Ruqaa, Copyright 2015-2021 The Aref Ruqaa Project Authors
- Tajawal, Copyright 2017 Boutros International

## Voice
Free neural voices through the `edge-tts` package (Microsoft Edge read-aloud service, no key). It is an unofficial client, so the service can change or limit use without notice. If it fails, the video is rendered without voice.

## Footage and music
None. All visuals are drawn by the code. No stock footage or music is used.
