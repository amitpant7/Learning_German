#!/usr/bin/env python3
"""
Gemini TTS fallback for headwords with no native Wikimedia Commons recording.
Replaces edge-tts Katja as the fallback voice (user decision, 2026-12-08).

- Model gemini-3.8-flash-tts, prebuilt voice "Kore", languageCode de-DE.
- The request text is ONLY the German to speak. Any instruction text in the
  prompt ("Sprich auf Hochdeutsch: …") gets read aloud — 8 s clips instead of 1.5 s.
- Cost control: one request per word, ~35 audio tokens each; a file that already
  exists is never regenerated; every call's token usage goes to the manifest.
- Key: GEMINI_API_KEY from the repo's gitignored .env (or the environment). Never printed.

Jobs file: JSON list of {"text": "<German to speak>", "file": "de_gemini_<slug>.mp3"}
(optionally "german": the note's German field, for the record). Use spoken_text()
to derive "text" from a German field when there's no hand-written override.

Usage:
  python3 A2/scripts/gemini_tts.py jobs.json --outdir <dir> [--manifest <dir>/gemini_tts.json]
"""

import argparse
import base64
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

MODEL = "gemini-3.8-flash-tts"
VOICE = "Kore"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def api_key():
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"]
    with open(os.path.join(ROOT, ".env")) as fh:
        for line in fh:
            if line.startswith("GEMINI_API_KEY="):
                return line.split("=", 1)[1].strip()
    sys.exit("GEMINI_API_KEY not found in environment or .env")


def slug(text):
    t = text.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        t = t.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "_", t).strip("_")


def spoken_text(german):
    """'die EC-Karte, -n' -> 'die EC-Karte'; 'um|ziehen, er zieht um, …' -> 'umziehen';
    'einverstanden sein (mit + D.)' -> 'einverstanden sein'. Override by hand where this is wrong
    (abbreviations: 'usw.' -> 'und so weiter', 'der Pkw' -> 'der PKW')."""
    t = german.split(",")[0]
    t = re.sub(r"\([^)]*\)", "", t).replace("|", "")
    return re.sub(r"\s+", " ", t).strip()


def pcm_from_response(data, mime):
    """Return (raw s16le mono PCM, sample rate). Gemini may send bare PCM ("audio/L16;rate=24000")
    or a complete WAV file ("audio/wav") whose trailing metadata chunk (an AI-provenance label) must
    NOT be decoded as sound — doing so put a click at the start and ~0.15 s of noise at the end of
    every clip made before 2026-12-11."""
    if data[:4] == b"RIFF" and data[8:12] == b"WAVE":
        pos, rate, pcm = 12, 24000, None
        while pos + 8 <= len(data):
            cid, size = data[pos:pos + 4], int.from_bytes(data[pos + 4:pos + 8], "little")
            body = data[pos + 8:pos + 8 + size]
            if cid == b"fmt ":
                rate = int.from_bytes(body[4:8], "little")
                assert int.from_bytes(body[0:2], "little") == 1 and int.from_bytes(body[14:16], "little") == 16, "not 16-bit PCM"
            elif cid == b"data":
                pcm = body
            pos += 8 + size + (size & 1)
        assert pcm is not None, "WAV without data chunk"
        return pcm, rate
    m = re.search(r"rate=(\d+)", mime)
    return data, int(m.group(1)) if m else 24000


def synth(key, text):
    body = {"contents": [{"parts": [{"text": text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"languageCode": "de-DE",
                                                  "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}}}}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    for attempt in range(6):
        req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                     headers={"x-goog-api-key": key, "Content-Type": "application/json"})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=120))
            part = r["candidates"][0]["content"]["parts"][0]["inlineData"]
            return base64.b64decode(part["data"]), part.get("mimeType", ""), r.get("usageMetadata", {})
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")
            if e.code in (429, 500, 503) and attempt < 5:
                m = re.search(r'"retryDelay":\s*"(\d+)', msg)
                wait = int(m.group(1)) + 2 if m else 20 * (attempt + 1)
                print(f"    HTTP {e.code} — retry in {wait}s", flush=True)
                time.sleep(wait)
                continue
            raise SystemExit(f"HTTP {e.code}: {msg[:300]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("jobs")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--manifest", help="default: <outdir>/gemini_tts.json")
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    manifest_path = args.manifest or os.path.join(args.outdir, "gemini_tts.json")
    manifest = json.load(open(manifest_path)) if os.path.exists(manifest_path) else {}
    jobs = json.load(open(args.jobs))
    key = api_key()
    made = skipped = tokens = 0
    for j in jobs:
        dest = os.path.join(args.outdir, j["file"])
        if os.path.exists(dest) and os.path.getsize(dest) > 0:
            skipped += 1
            continue
        data, mime, usage = synth(key, j["text"])
        pcm, rate = pcm_from_response(data, mime)
        with tempfile.NamedTemporaryFile(suffix=".pcm") as tmp:
            tmp.write(pcm)
            tmp.flush()
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le",
                            "-ar", str(rate), "-ac", "1",
                            "-i", tmp.name, "-b:a", "64k", dest], check=True)
        out_tokens = usage.get("candidatesTokenCount", 0)
        tokens += out_tokens
        manifest[j["file"]] = {"text": j["text"], "german": j.get("german", ""), "model": MODEL, "voice": VOICE,
                               "audio_tokens": out_tokens, "generated": datetime.date.today().isoformat()}
        with open(manifest_path, "w") as fh:
            json.dump(manifest, fh, ensure_ascii=False, indent=1)
        made += 1
        print(f"  {j['file']:40s} {j['text']!r}  {out_tokens} tok", flush=True)
        time.sleep(1)
    print(f"generated {made}, skipped {skipped} (already exist), audio tokens this run {tokens}")


if __name__ == "__main__":
    main()
