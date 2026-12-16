"""Shared look and timing helpers for every scene (Manim Community Edition)."""
import json
import os

import numpy as np
from manim import *  # noqa: F403  (scenes use the whole Manim namespace through this module)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

from engine.fmt import FPS, FRAME_H, FRAME_W, H, PORTRAIT, SAFE_BOTTOM, SAFE_TOP, SAFE_W, W  # noqa: E402
from engine.style import *  # noqa: E402,F403  (BG, FONT, palette, LEAD, TAIL)

config.background_opacity = 0.0   # transparent render; engine/post.py lays it on BG
config.pixel_width, config.pixel_height = W, H
config.frame_width, config.frame_height = FRAME_W, FRAME_H
config.frame_rate = FPS
Text.set_default(font=FONT)   # noqa: F405


def label(s, size=0.42, color=None, slant=NORMAL, weight=NORMAL, font=None):
    """Text in the body font; size is the cap height in units (0.42 reads well, 0.38 is the floor on a fill)."""
    t = Text(s, font=font or FONT, color=color or INK, slant=slant, weight=weight, font_size=48)
    return t.scale(size / 0.48 * 0.5)


def heading(s, size=0.7, color=None, weight=BOLD):
    return label(s, size, color or INK, weight=weight, font=HEAD)


def mono(s, size=0.38, color=None, weight=NORMAL):
    return label(s, size, color or INK, weight=weight, font=MONO)


def tex(s, size=1.0, color=None, t2c=None):
    """LaTeX maths (native MathTex). Colour parts with t2c={"n": GREEN} or \\textcolor{...} via substrings."""
    m = MathTex(s, color=color or INK, tex_to_color_map=t2c or {})
    return m.scale(size)


def fit(mob, width=None, height=None):
    """Shrink (never grow) mob to fit width (default: the safe width) and an optional height."""
    width = width or SAFE_W
    if mob.width > width:
        mob.scale_to_fit_width(width)
    if height and mob.height > height:
        mob.scale_to_fit_height(height)
    return mob


def wash(mob, color, opacity=0.45):
    mob.set_fill(color, opacity).set_stroke(color, 0)
    return mob


def ink(mob, color=None, width=4):
    mob.set_stroke(color or INK, width).set_fill(opacity=0)
    return mob


class WScene(MovingCameraScene):
    """A narrated scene. name must match a SCENES key in script.py. Silent scenes set silent_len."""
    name = None
    silent_len = 6.0

    def setup(self):
        super().setup()
        os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
        jp = os.path.join(ROOT, "audio", self.name + ".json")
        if os.path.exists(jp):
            with open(jp) as f:
                a = json.load(f)
            self._text = "".join(a["chars"]).lower()
            self._start = a["start"]
            self.audio_len = a["duration"]
        else:
            self._text, self._start, self.audio_len = "", [], self.silent_len

    @property
    def now(self):
        return self.time

    def t(self, phrase, nth=1, end=False):
        """Time (s) at which the phrase is spoken; nth picks a later occurrence."""
        if not self._start:
            raise ValueError(f"{self.name}: no narration timing; use self.at(seconds) in silent scenes")
        p, i = phrase.lower(), -1
        for _ in range(nth):
            i = self._text.find(p, i + 1)
            if i < 0:
                raise ValueError(f"{self.name}: cue not found: {phrase!r}")
        if end:
            i = min(i + len(p), len(self._start) - 1)
        return self._start[i] + LEAD

    def _hold(self, target, what):
        dt = target - self.now
        if dt > 1 / FPS:
            self.wait(dt)
        elif dt < -0.25:
            print(f"  [late {-dt:.2f}s] {self.name}: {what}")

    def go(self, phrase, nth=1, off=0.0, end=False):
        """Hold until the phrase is spoken (off shifts the cue, negative = earlier)."""
        self._hold(self.t(phrase, nth, end) + off, repr(phrase))

    def at(self, seconds):
        """Hold until an absolute scene time; the cue for silent scenes and slides."""
        self._hold(seconds, f"{seconds:.2f}s")

    def cue(self, phrase, silent_at, nth=1, off=0.0):
        """go(phrase) once narration is aligned, else at(silent_at): drafts render before the audio exists."""
        if self._start:
            self.go(phrase, nth=nth, off=off)
        else:
            self.at(silent_at)

    def left(self, phrase, nth=1, off=0.0, lo=0.3, hi=9.0):
        """Seconds until the phrase, clipped to [lo, hi]: handy as a run_time."""
        return float(np.clip(self.t(phrase, nth) + off - self.now, lo, hi))

    def finish(self):
        dt = self.audio_len + LEAD + TAIL - self.now
        if dt > 0:
            self.wait(dt)
        with open(os.path.join(ROOT, "out", self.name + ".meta.json"), "w") as f:
            json.dump({"duration": self.now, "format": [W, H]}, f)


def path_through(points, color=None, width=4, smooth=False):
    m = VMobject()
    pts = [np.array([p[0], p[1], 0.0]) for p in points]
    if smooth:
        m.set_points_smoothly(pts)
    else:
        m.set_points_as_corners(pts)
    m.set_stroke(color or INK, width).set_fill(opacity=0)
    m.joint_type = LineJointType.ROUND
    m.cap_style = CapStyleType.ROUND
    return m


def region(points, color, opacity=0.4):
    m = VMobject()
    m.set_points_as_corners([np.array([p[0], p[1], 0.0]) for p in points] + [np.array([points[0][0], points[0][1], 0.0])])
    return wash(m, color, opacity)


def bloom(mob, **kw):
    return FadeIn(mob, scale=0.88, rate_func=rate_functions.ease_out_cubic, **kw)


def curved_arrow(a, b, bend=-0.6, color=None, width=3.5, tip=0.13):
    color = color or INK
    a, b = (np.append(np.array(p, float), 0.0)[:3] for p in (a, b))
    arc = ArcBetweenPoints(a, b, angle=bend)
    ink(arc, color, width)
    e, e0 = arc.point_from_proportion(1.0), arc.point_from_proportion(0.97)
    ang = np.arctan2(e[1] - e0[1], e[0] - e0[0])
    head = wash(Triangle().scale(tip).rotate(ang - PI / 2), color, 0.95).move_to(e)
    return VGroup(arc, head)
