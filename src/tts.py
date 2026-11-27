"""Free text-to-speech via Microsoft Edge voices (edge-tts, no key). Falls back to silence."""
import asyncio
import subprocess


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


async def _one(text, voice, rate, path):
    import edge_tts
    await edge_tts.Communicate(text, voice, rate=rate).save(path)


def synth(texts, voice, rate, outdir):
    paths = []
    for i, t in enumerate(texts):
        p = f"{outdir}/line{i}.mp3"
        try:
            asyncio.run(_one(t, voice, rate, p))
            paths.append(p)
        except Exception as e:  # network/voice issue: video is built without narration
            print(f"  TTS unavailable ({type(e).__name__}); continuing silent")
            return None
    return paths
