"""Frame geometry from script.FORMAT: "16:9" (1920x1080, YouTube, beamer) or "9:16" (1080x1920, Shorts, Reels).

One Manim unit is 135 px in both formats, so sizes look the same on screen.
Safe area: 16:9 |x| < 6.8, |y| < 3.6.  9:16 |x| < 3.4, -4.6 < y < 6.2 (the platform UI covers the bottom).
"""
import os

try:
    import script
    FORMAT = os.environ.get("EV_FORMAT") or getattr(script, "FORMAT", "16:9")
except ImportError:
    FORMAT = os.environ.get("EV_FORMAT", "16:9")

if FORMAT == "16:9":
    W, H = 1920, 1080
elif FORMAT == "9:16":
    W, H = 1080, 1920
else:
    raise SystemExit(f"unknown FORMAT {FORMAT!r}; use '16:9' or '9:16'")

FPS = 30
FRAME_H = 8.0 if H <= W else 8.0 * H / W
FRAME_W = FRAME_H * W / H
PORTRAIT = H > W
# safe area in Manim units (see the docstring); keep text and key objects inside it
SAFE_W = 6.8 if PORTRAIT else 13.6
SAFE_TOP, SAFE_BOTTOM = (6.2, -4.6) if PORTRAIT else (3.6, -3.6)
