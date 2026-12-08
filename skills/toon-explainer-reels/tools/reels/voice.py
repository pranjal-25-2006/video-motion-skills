"""Voice a reel locally: Kokoro TTS per line (via the free HyperFrames CLI) -> pitch/clean -> word timings -> lip-sync envelope.

Reads  videos/<slug>/script.json, writes videos/<slug>/assets/voice/<id>.wav and videos/<slug>/voice.json.
Run with a Python that has kokoro-onnx, soundfile, numpy and faster-whisper:
  <py> tools/reels/voice.py free-google-ai-tools [--only l03,l07]
"""
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[2]
# HyperFrames CLI (Apache-2.0): a global install if there is one, else npx
HF = [shutil.which("hyperframes")] if shutil.which("hyperframes") else [shutil.which("npx") or "npx", "--yes", "hyperframes@0.8.188"]
FPS = 30
LOUD = "highpass=f=80,acompressor=threshold=-22dB:ratio=3.5:attack=4:release=60,loudnorm=I=-14:TP=-1.5:LRA=7"


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    if r.returncode:
        raise SystemExit(f"failed: {cmd}\n{r.stdout[-800:]}\n{r.stderr[-800:]}")
    return r


def synth(line, who, out):
    env = dict(os.environ, HYPERFRAMES_NO_TELEMETRY="1", DO_NOT_TRACK="1", HYPERFRAMES_SKIP_SKILLS="1",
               HYPERFRAMES_PYTHON=sys.executable)
    raw = out.with_suffix(".raw.wav")
    lang = ["--lang", who["lang"]] if who.get("lang") else []
    run([*HF, "tts", line["text"], "--voice", who["voice"], "--speed", str(who["speed"]), *lang, "-o", str(raw)], env=env)
    p = who.get("pitch", 1.0)
    sr = sf.info(str(raw)).samplerate
    # pitch shift without changing length, trim edge silence, 44.1k mono
    # "loud": true on a cast entry = tighter compression + per-line loudnorm to -14 LUFS (reels mixed under SFX)
    clean = (LOUD if who.get("loud") else "highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,volume=1.0")
    af = (f"asetrate={sr}*{p},aresample=44100,atempo={1 / p:.4f},"
          "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
          "silenceremove=start_periods=1:start_threshold=-45dB,areverse," + clean)
    run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af", af, "-ar", "44100", "-ac", "1", str(out)])
    raw.unlink()


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def word_times(model, wav, text, dur):
    segs, _ = model.transcribe(str(wav), language="en", word_timestamps=True, initial_prompt=text)
    heard = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    script = text.split()
    a, b = [norm(w) for w in script], [norm(h[0]) for h in heard]
    times = [None] * len(script)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                times[i1 + k] = (heard[j1 + k][1], heard[j1 + k][2])
        elif op == "replace" and i2 > i1:
            t0, t1 = heard[j1][1], heard[j2 - 1][2]
            weights = [max(len(script[i]), 2) for i in range(i1, i2)]
            acc = t0
            for k, i in enumerate(range(i1, i2)):
                span = (t1 - t0) * weights[k] / sum(weights)
                times[i] = (acc, acc + span)
                acc += span
    # fill gaps (insertions whisper missed) by interpolating between neighbours
    for i, t in enumerate(times):
        if t is None:
            prev_end = times[i - 1][1] if i and times[i - 1] else 0.0
            nxt = next((times[j][0] for j in range(i + 1, len(times)) if times[j]), dur)
            times[i] = (prev_end, max(prev_end + 0.12, nxt))
    return [{"text": w, "start": round(s, 3), "end": round(e, 3)} for w, (s, e) in zip(script, times)]


def mouth_env(wav, gate=42):
    """Per-frame mouth openness 0..1 from RMS, smoothed, with a noise gate (gate dB below full scale)."""
    y, sr = sf.read(str(wav))
    if y.ndim > 1:
        y = y.mean(1)
    hop = sr // FPS
    n = len(y) // hop + 1
    rms = np.array([np.sqrt(np.mean(y[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    db = 20 * np.log10(rms + 1e-9)
    v = np.clip((db + gate) / 26, 0, 1)
    v = np.convolve(v, [0.25, 0.5, 0.25], mode="same")
    return [round(float(x), 2) for x in v]


def main():
    slug = sys.argv[1]
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
    proj = ROOT / "videos" / slug
    script = json.loads((proj / "script.json").read_text(encoding="utf-8"))
    vdir = proj / "assets" / "voice"
    vdir.mkdir(parents=True, exist_ok=True)
    out_path = proj / "voice.json"
    prev = {l["id"]: l for l in json.loads(out_path.read_text(encoding="utf-8"))["lines"]} if out_path.exists() else {}

    from faster_whisper import WhisperModel
    model = WhisperModel("small.en", device="cpu", compute_type="int8")
    lines = []
    for line in script["lines"]:
        wav = vdir / f"{line['id']}.wav"
        if only is None or line["id"] in only or line["id"] not in prev:
            synth(line, script["cast"][line["who"]], wav)
            dur = float(sf.info(str(wav)).duration)
            words = word_times(model, wav, line["text"], dur)
            entry = {**line, "file": f"assets/voice/{line['id']}.wav", "duration": round(dur, 3),
                     "words": words,
                     "mouth": mouth_env(wav, 36 if script["cast"][line["who"]].get("loud") else 42)}
        else:
            entry = {**prev[line["id"]], **line}
        lines.append(entry)
        print(f"{entry['id']} {entry['who']:8s} {entry['duration']:5.2f}s  {entry['text']}")
    out_path.write_text(json.dumps({"fps": FPS, "lines": lines}, indent=1), encoding="utf-8")
    print(f"total speech {sum(l['duration'] for l in lines):.2f}s -> {out_path}")


if __name__ == "__main__":
    main()
