#!/usr/bin/env python3
"""Hören practice: turn a dialog.json into listening mp3s in German accents (driven by the /hören skill).

  de  Germany      Gemini TTS (same model as the card audio): f=Kore, m=Puck — slowed to 0.88x (Gemini speaks ~170 wpm)
  at  Austria      edge-tts de-AT: f=IngridNeural, m=JonasNeural   (normal rate)
  ch  Switzerland  edge-tts de-CH: f=LeniNeural,  m=JanNeural      (normal rate, Swiss *Standard* German)
All land at a similar A1-friendly pace (~120–130 wpm incl. pauses).

Default is two versions: Germany + one regional accent, alternating by the folder number
(even NN → Schweiz, odd NN → Österreich), so a run of dialogues covers both. Override with --accents de,at,ch.

One clip per line, built in a temporary <dir>/.clips/ that is deleted after a successful run (kept after a
failure, so a re-run doesn't re-pay Gemini for lines already made; --keep-clips keeps it anyway), 0.8 s between
lines, loudness-normalised. Writes 1_Deutschland.mp3, 2_Oesterreich.mp3 / 2_Schweiz.mp3, 0_beide.mp3 (both back
to back, for background listening) and dialog.md (German + English). --phone then copies the folder's files to
the phone's "Internal shared storage/Hören/<folder>/" over MTP (gio), checksum-verified.

Usage: python3 A1/scripts/make_dialogue_audio.py Hören/<NN_title> [--accents de,ch] [--phone] [--keep-clips]
       python3 A1/scripts/make_dialogue_audio.py Hören/<NN_title> --copy-only     (phone copy, no audio work)
dialog.json: {"title", "level", "kapitel": [N, …], "speakers": {"Name": "f"|"m"},
              "lines": [["Name", "German"], …], "english": ["Name: …", …]}
Gemini key comes from the repo's gitignored .env via gemini_tts.api_key() — never printed.
"""
import argparse, asyncio, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "A2", "scripts"))
import gemini_tts  # noqa: E402
import edge_tts     # noqa: E402

VERSIONS = {
    # code: (output name, engine, voices, speed: Gemini = ffmpeg atempo factor, edge = rate string)
    "de": ("Deutschland", "gemini", {"f": "Kore", "m": "Puck"}, 0.88),
    "at": ("Oesterreich", "edge", {"f": "de-AT-IngridNeural", "m": "de-AT-JonasNeural"}, "+0%"),
    "ch": ("Schweiz", "edge", {"f": "de-CH-LeniNeural", "m": "de-CH-JanNeural"}, "+0%"),
}
COMBINED = {2: "0_beide", 3: "0_alle_drei"}
GAP_LINE, GAP_VERSION = 0.8, 3.0
PHONE_DIR = "Internal shared storage/Hören"


def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def to_wav(src, dst, fade=False):
    af = ["-af", "afade=t=in:d=0.008,areverse,afade=t=in:d=0.008,areverse"] if fade else []
    ff("-i", src, *af, "-ar", "24000", "-ac", "1", dst)


def silence(dst, secs):
    ff("-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(secs), dst)


def duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", path]))


def gemini_clip(key, text, voice, dst):
    gemini_tts.VOICE = voice
    data, mime, usage = gemini_tts.synth(key, text)
    pcm, rate = gemini_tts.pcm_from_response(data, mime)
    with tempfile.NamedTemporaryFile(suffix=".pcm") as tmp:
        tmp.write(pcm); tmp.flush()
        ff("-f", "s16le", "-ar", str(rate), "-ac", "1", "-i", tmp.name, dst)
    return usage.get("candidatesTokenCount", 0)


def concat(wavs, out_mp3):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as lst:
        lst.writelines(f"file '{w}'\n" for w in wavs)
    ff("-f", "concat", "-safe", "0", "-i", lst.name, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
       "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k", out_mp3)
    os.unlink(lst.name)


def default_accents(d):
    m = re.match(r"(\d+)", os.path.basename(d))
    return ["de", "ch" if m and int(m.group(1)) % 2 == 0 else "at"]


def check(dlg):
    """Fail before any paid TTS call if the dialog.json is malformed."""
    for k in ("title", "speakers", "lines", "english"):
        assert dlg.get(k), f"dialog.json: missing {k}"
    assert set(dlg["speakers"].values()) <= {"f", "m"}, "speakers must map to 'f' or 'm'"
    for spk, text in dlg["lines"]:
        assert spk in dlg["speakers"], f"unknown speaker {spk!r}"
        assert not re.search(r"\d", text), f"digit in line (write numbers as words): {text}"
    assert len(dlg["english"]) == len(dlg["lines"]), \
        f"{len(dlg['english'])} English lines for {len(dlg['lines'])} German lines"
    words = sum(len(re.findall(r"[\wÄÖÜäöüß]+", t)) for _, t in dlg["lines"])
    print(f"{dlg['title']}: {len(dlg['lines'])} lines, {words} words", flush=True)


def copy_to_phone(d):
    mounts = subprocess.run(["gio", "mount", "-l"], capture_output=True, text=True).stdout
    roots = re.findall(r"-> (mtp://\S+?)/?$", mounts, re.M)
    if not roots:
        print("PHONE: not connected (no MTP device) — files are only on the computer")
        return False
    dest = f"{roots[0]}/{PHONE_DIR}/{os.path.basename(d)}"
    subprocess.run(["gio", "mkdir", "-p", dest], check=True)
    bad = []
    for name in sorted(os.listdir(d)):
        src = os.path.join(d, name)
        if name.startswith(".") or not os.path.isfile(src):
            continue
        target = f"{dest}/{name}"
        subprocess.run(["gio", "remove", target], capture_output=True)   # this gio has no copy -f
        subprocess.run(["gio", "copy", src, target], check=True)
        got = subprocess.run(["gio", "cat", target], capture_output=True, check=True).stdout
        if hashlib.md5(got).digest() != hashlib.md5(open(src, "rb").read()).digest():
            bad.append(name)
    print(f"PHONE: copied to {PHONE_DIR}/{os.path.basename(d)}" + (f" — CHECKSUM MISMATCH: {bad}" if bad else " — all checksums match"))
    return not bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--accents", help="comma list of de,at,ch (default: de + at/ch alternating by folder number)")
    ap.add_argument("--phone", action="store_true", help="copy the finished folder to the phone over MTP")
    ap.add_argument("--copy-only", action="store_true", help="skip audio, just copy an existing folder to the phone")
    ap.add_argument("--keep-clips", action="store_true")
    a = ap.parse_args()
    d = os.path.abspath(a.dir)
    if a.copy_only:
        sys.exit(0 if copy_to_phone(d) else 1)
    accents = a.accents.split(",") if a.accents else default_accents(d)
    assert all(c in VERSIONS for c in accents), f"accents must be from {list(VERSIONS)}"
    dlg = json.load(open(os.path.join(d, "dialog.json")))
    check(dlg)
    clips = os.path.join(d, ".clips"); os.makedirs(clips, exist_ok=True)
    gap = os.path.join(clips, "gap_line.wav"); silence(gap, GAP_LINE)
    vgap = os.path.join(clips, "gap_version.wav"); silence(vgap, GAP_VERSION)
    key = None
    tokens = 0
    per_version = []
    for n, code in enumerate(accents, 1):
        label, engine, voices, speed = VERSIONS[code]
        name = f"{n}_{label}"
        wavs = []
        for i, (spk, text) in enumerate(dlg["lines"]):
            voice = voices[dlg["speakers"][spk]]
            wav = os.path.join(clips, f"{code}_{i:02d}.wav")
            meta = wav + ".txt"   # voice/speed/text the clip was made from; any change regenerates it
            sig = f"{voice}|{speed}|{text}|v2"   # v2: WAV-aware Gemini decode + edge fades
            if not (os.path.exists(wav) and os.path.exists(meta) and open(meta).read() == sig):
                raw = wav + ".raw.wav"
                if engine == "gemini":
                    cached = os.path.join(clips, f"gemini_{voice}_{i:02d}.wav")   # raw Gemini audio, paid once
                    cmeta = cached + ".txt"
                    if not (os.path.exists(cached) and os.path.exists(cmeta) and open(cmeta).read() == text):
                        key = key or gemini_tts.api_key()
                        tokens += gemini_clip(key, text, voice, cached)
                        open(cmeta, "w").write(text)
                        time.sleep(1)
                    ff("-i", cached, "-af", f"atempo={speed}", raw)
                else:
                    mp3 = wav + ".mp3"
                    asyncio.run(edge_tts.Communicate(text, voice, rate=speed).save(mp3))
                    to_wav(mp3, raw); os.unlink(mp3)
                to_wav(raw, wav, fade=True); os.unlink(raw)
                open(meta, "w").write(sig)
            wavs += [wav, gap]
        out = os.path.join(d, f"{name}.mp3")
        concat(wavs[:-1], out)
        per_version.append(wavs[:-1])
        print(f"{name}.mp3  {duration(out):.0f}s", flush=True)
    if len(per_version) > 1:
        allw = []
        for w in per_version:
            allw += w + [vgap]
        out = os.path.join(d, COMBINED.get(len(per_version), "0_alle") + ".mp3")
        concat(allw[:-1], out)
        print(f"{os.path.basename(out)}  {duration(out):.0f}s", flush=True)
    with open(os.path.join(d, "dialog.md"), "w") as fh:
        fh.write(f"# {dlg['title']}\n\n")
        fh.writelines(f"**{s}:** {t}  \n" for s, t in dlg["lines"])
        fh.write("\n<details><summary>English</summary>\n\n")
        fh.writelines(f"{e}  \n" for e in dlg["english"])
        fh.write("\n</details>\n")
    print(f"Gemini audio tokens this run: {tokens} (≈ ${tokens * 9 / 1e6:.3f} at $9/1M; $18/1M from 2027)")
    if not a.keep_clips:
        shutil.rmtree(clips)
    if a.phone:
        copy_to_phone(d)


if __name__ == "__main__":
    main()
