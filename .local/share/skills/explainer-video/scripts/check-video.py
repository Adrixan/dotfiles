#!/usr/bin/env python3
"""Technical check of a finished video, any origin; needs only ffmpeg and ffprobe.

check-video.py VIDEO [--still 3] [--pause 1.5] [--sheet SHEET.jpg]
Prints one line per finding (FAIL or WARN, time, fix); exit 1 on a FAIL, 2 when the file cannot be read.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

LUFS = -16.0  # target of make.py final
SIZES = {(1920, 1080), (1080, 1920)}


def run(*cmd: str) -> str:
    r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, check=False)
    if r.returncode:
        print(f"{cmd[0]} failed: {r.stderr.strip()[-400:]}", file=sys.stderr)
        sys.exit(2)
    return r.stdout + r.stderr


def spans(log: str, key: str, end: float) -> list[tuple[float, float]]:
    """(start, end) pairs of a detect filter; a span still open at the end of the file ends there."""
    starts = [float(x) for x in re.findall(rf"{key}_start: ?(-?[\d.]+)", log)]
    ends = [float(x) for x in re.findall(rf"{key}_end: ?(-?[\d.]+)", log)]
    return [(max(s, 0.0), ends[i] if i < len(ends) else end) for i, s in enumerate(starts)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", type=Path)
    ap.add_argument("--still", type=float, default=3.0, help="longest still picture in seconds (slide videos: 8)")
    ap.add_argument("--pause", type=float, default=1.5, help="longest silence in seconds")
    ap.add_argument("--sheet", type=Path, help="write a contact sheet of 20 frames")
    a = ap.parse_args()
    src = str(a.video.resolve())
    info = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", src).strip())
    dur = float(info["format"]["duration"])
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    audio = any(s["codec_type"] == "audio" for s in info["streams"])
    if video is None:
        print("no video stream", file=sys.stderr)
        return 2
    found: list[tuple[str, str]] = []

    size = (video["width"], video["height"])
    if size not in SIZES:
        found.append(("WARN", f"size {size[0]}x{size[1]}: expected 1920x1080 or 1080x1920"))

    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-vf",
           f"scale=320:-2,blackdetect=d=0.2:pix_th=0.04,freezedetect=n=-60dB:d={a.still}"]
    if audio:
        cmd += ["-af", f"silencedetect=n=-45dB:d={min(0.5, a.pause)},ebur128=peak=true"]
    log = run(*cmd, "-f", "null", "-")

    for s, e in spans(log, "black", dur):
        found.append(("FAIL", f"{s:.1f}-{e:.1f} s black picture: missing scene or gap in the cut"))
    for s, e in spans(log, "freeze", dur):
        found.append(("WARN", f"{s:.1f}-{e:.1f} s picture stands still: move something or cut earlier"))
    if not audio:
        found.append(("WARN", "no audio track"))
    else:
        for s, e in spans(log, "silence", dur):
            if s < 0.1:
                found.append(("WARN", f"0.0-{e:.1f} s silent start: begin with the first word"))
            elif e - s > a.pause and e < dur - 0.1:
                found.append(("WARN", f"{s:.1f}-{e:.1f} s pause in the sound: shorten it"))
        summary = log[log.rfind("Summary:"):]
        level = re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", summary)
        peak = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", summary)
        lufs = float(level.group(1)) if level else float("-inf")
        if lufs <= -60:
            found.append(("FAIL", "the audio track is silent"))
        elif abs(lufs - LUFS) > 2:
            found.append(("FAIL" if abs(lufs - LUFS) > 6 else "WARN",
                          f"loudness {lufs:.1f} LUFS, target {LUFS:.0f}: normalise with loudnorm"))
        if peak and float(peak.group(1)) > -0.5:
            found.append(("WARN", f"true peak {peak.group(1)} dBFS: distorts after upload, limit to -1.5"))

    if a.sheet:
        tile = "5x4" if size[0] > size[1] else "10x2"
        run("ffmpeg", "-y", "-v", "error", "-i", src, "-vf", f"fps=20/{dur:.3f},scale=320:-2,tile={tile}",
            "-frames:v", "1", "-update", "1", str(a.sheet.resolve()))
        print(f"sheet: {a.sheet}")
    for level_, text in found:
        print(f"{level_} {text}")
    failed = any(level_ == "FAIL" for level_, _ in found)
    print(f"{'FAIL' if failed else 'PASS'}: {a.video.name}, {dur:.1f} s, {len(found)} finding(s)")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
