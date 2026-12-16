"""Contact sheet for review: .venv/bin/python sheet.py s01 1 4 8 12  ->  out/sheet_s01_0.jpg"""
import os
import subprocess
import sys

import cv2
import numpy as np

from engine.fmt import H, W
from script import SCENES

n = next(k for k, _ in SCENES if k.startswith(sys.argv[1]))
ts = sys.argv[2:]
subprocess.run([sys.executable, "engine/post.py", n, "--still", *ts], capture_output=True, check=False)
tw, th = (960, 540) if W > H else (432, 768)
per_row = 2 if W > H else 4
ims = []
for t in ts:
    im = cv2.imread(f"out/{n}_{float(t):06.2f}.jpg")
    if im is None:
        print(f"no still at {t}s (beyond the scene end?)")
        continue
    im = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
    cv2.putText(im, f"{float(t):.1f}s", (12, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (60, 60, 220), 2)
    ims.append(im)
if not ims:
    sys.exit("no stills; render the scene first")
while len(ims) % per_row:
    ims.append(np.full_like(ims[0], 128))
rows = [np.hstack(ims[i:i + per_row]) for i in range(0, len(ims), per_row)]
tag = sys.argv[1] + ("_" + os.environ["TAG"] if os.environ.get("TAG") else "")
for k in range(0, len(rows), 3):
    fn = f"out/sheet_{tag}_{k // 3}.jpg"
    cv2.imwrite(fn, np.vstack(rows[k:k + 3]), [cv2.IMWRITE_JPEG_QUALITY, 85])
    print(fn)
