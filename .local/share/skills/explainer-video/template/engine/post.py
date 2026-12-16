"""Compositor: lays the transparent Manim render over the style's background colour.
usage: python engine/post.py <scene_name> [--still T ...]
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from engine.fmt import FPS, H, W  # noqa: E402
from engine.style import BG, XFADE  # noqa: E402

BG_RGB = np.array([int(BG[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def find_movie(name):
    hits = []
    for dp, _, fs in os.walk(os.path.join(ROOT, "media")):
        if "partial_movie_files" in dp:
            continue
        hits += [os.path.join(dp, f) for f in fs if f == name + ".mov"]
    if not hits:
        raise FileNotFoundError(f"no render for {name}; run make.py render first")
    return max(hits, key=os.path.getmtime)


def frames(path):
    p = subprocess.Popen(["ffmpeg", "-loglevel", "quiet", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
                         stdout=subprocess.PIPE, bufsize=W * H * 4 * 4)
    n = W * H * 4
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 4)
    p.wait()


def render(rgba, k):
    a = rgba[..., 3:].astype(np.float32) / 255 * k
    rgb = rgba[..., :3].astype(np.float32) / 255
    out = rgb * a + BG_RGB[None, None] * (1 - a)
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)


def main():
    name = sys.argv[1]
    stills = [float(x) for x in sys.argv[3:]] if len(sys.argv) > 2 and sys.argv[2] == "--still" else None
    meta_p = os.path.join(ROOT, "out", name + ".meta.json")
    dur = json.load(open(meta_p))["duration"] if os.path.exists(meta_p) else 1e9

    def k_at(t):  # no fade-in (open on the hook); fade out at the scene end
        k = max(min((dur - t) / XFADE, 1.0), 0.0)
        return k * k * (3 - 2 * k)

    src = find_movie(name)
    if stills is not None:
        want = {round(s * FPS): s for s in stills}
        for i, fr in enumerate(frames(src)):
            if i in want:
                fn = os.path.join(ROOT, "out", f"{name}_{want[i]:06.2f}.jpg")
                cv2.imwrite(fn, render(fr, k_at(i / FPS))[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
                print(fn)
            if i > max(want):
                break
        return
    dst = os.path.join(ROOT, "out", name + ".mp4")
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                            "-crf", "18", "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
    n = 0
    for i, fr in enumerate(frames(src)):
        enc.stdin.write(render(fr, k_at(i / FPS)).tobytes())
        n += 1
    enc.stdin.close()
    if enc.wait() != 0:
        sys.exit(f"{name}: ffmpeg encode failed")
    print(f"{name}: {n} frames -> {dst}")


if __name__ == "__main__":
    main()
