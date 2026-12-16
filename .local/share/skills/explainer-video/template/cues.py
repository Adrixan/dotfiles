"""Print sentence start times per scene: .venv/bin/python cues.py s01 s02"""
import glob
import json
import re
import sys

from engine.style import LEAD

for n in sys.argv[1:]:
    hits = glob.glob(f"audio/{n}*.json")
    if not hits:
        print(f"== {n}: no timing file (silent scene or align.py not run)")
        continue
    with open(hits[0]) as f:
        a = json.load(f)
    txt = "".join(a["chars"])
    st = a["start"]
    print(f"== {hits[0]}  ({a['duration']:.1f}s)")
    for m in re.finditer(r"[^.?!]+[.?!]?", txt):
        if not m.group().strip():
            continue
        s = m.start() + (len(m.group()) - len(m.group().lstrip()))
        print(f"{st[s] + LEAD:6.2f}  {m.group().strip()}")
