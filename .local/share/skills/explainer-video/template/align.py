"""Turn one narration recording into the timing file the engine reads (audio/<scene>.json).
usage: .venv/bin/python align.py <scene_name> <audio_file>

Works for any source: an ElevenLabs file from the Voice role, Peter's own recording (wav, m4a, mp3).
Language from script.LANG ("de" default); model from WHISPER_MODEL ("small", multilingual; "medium" for
hard audio). The first run downloads the model to ~/.cache/huggingface.
"""
import difflib
import json
import os
import re
import subprocess
import sys

import numpy as np
from faster_whisper import WhisperModel

import script

name, src = sys.argv[1], sys.argv[2]
text = re.sub(r"\s+", " ", dict(script.SCENES)[name].strip())
lang = getattr(script, "LANG", "de")
os.makedirs("audio", exist_ok=True)
wav = os.path.join("audio", name + ".wav")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ar", "48000", "-ac", "2", wav], check=True)
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]))

model = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8")
pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", wav, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                     capture_output=True, check=True).stdout
samples = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0
segs, _ = model.transcribe(samples, language=lang, word_timestamps=True, initial_prompt=text[:800])
heard = [(w.word, w.start, w.end) for s in segs for w in s.words]


def norm(w):
    # keep letters of every script (ä ö ü ß é ...) and digits; drop punctuation and quotes
    return re.sub(r"[\W_]", "", w.casefold().replace("ß", "ss"))


spans = [(m.start(), m.end(), norm(m.group())) for m in re.finditer(r"\S+", text)]
sm = difflib.SequenceMatcher(None, [s[2] for s in spans], [norm(h[0]) for h in heard], autojunk=False)
t0 = [None] * len(spans)
t1 = [None] * len(spans)
for a, b, n in sm.get_matching_blocks():
    for k in range(n):
        t0[a + k], t1[a + k] = heard[b + k][1], heard[b + k][2]

known = [i for i, v in enumerate(t0) if v is not None]
if not known:
    sys.exit("alignment failed: no words matched; check that the audio belongs to this scene and LANG is right")
for i in range(len(spans)):
    if t0[i] is None:  # interpolate words whisper heard differently (numbers, names, compounds)
        lo = max([k for k in known if k < i], default=None)
        hi = min([k for k in known if k > i], default=None)
        a = t1[lo] if lo is not None else 0.0
        b = t0[hi] if hi is not None else dur
        j0 = lo if lo is not None else -1
        j1 = hi if hi is not None else len(spans)
        f0, f1 = (i - j0) / (j1 - j0), (i + 1 - j0) / (j1 - j0)
        t0[i], t1[i] = a + (b - a) * f0, a + (b - a) * f1

start = [0.0] * len(text)
end = [0.0] * len(text)
prev = 0.0
for (c0, c1, _), a, b in zip(spans, t0, t1):
    for c in range(c0, c1):
        start[c] = a + (b - a) * (c - c0) / max(1, c1 - c0)
        end[c] = a + (b - a) * (c + 1 - c0) / max(1, c1 - c0)
for c in range(len(text)):
    if text[c].isspace():
        start[c] = end[c] = prev
    else:
        prev = end[c]

with open(os.path.join("audio", name + ".json"), "w") as f:
    json.dump({"text": text, "chars": list(text), "start": start, "end": end, "duration": dur}, f)
share = len(known) / len(spans)
print(f"{name}: {dur:.1f}s, matched {len(known)}/{len(spans)} words ({share:.0%})"
      + ("  << below 90 %: listen for a misread and regenerate or re-record" if share < 0.9 else ""))
