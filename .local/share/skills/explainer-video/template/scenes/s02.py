import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.cs import *  # noqa: E402,F403


class S02(WScene):
    name = "s02_halbieren"
    silent_len = 5.0

    def construct(self):
        src = '''
def suche(liste, ziel):
    lo, hi = 0, len(liste) - 1
    while lo <= hi:
        mitte = (lo + hi) // 2
        if liste[mitte] == ziel:
            return mitte
        if liste[mitte] < ziel:
            lo = mitte + 1
        else:
            hi = mitte - 1
    return -1
'''
        code = fit(code_block(src, "python", size=0.8))
        cost = tex(r"\log_2 n", 1.6, t2c={"n": GREEN})
        steps = label("Schritte", 0.4, MUTED).next_to(cost, DOWN, buff=0.35)
        right = VGroup(cost, steps)
        # one layout for both formats: side by side in 16:9, stacked in 9:16
        VGroup(code, right).arrange(DOWN if PORTRAIT else RIGHT, buff=1.0 if PORTRAIT else 1.6)
        self.add(code)
        self.cue("halbierst du", silent_at=1.2, off=-0.2)
        self.play(Write(cost), FadeIn(steps, shift=UP * 0.2), run_time=1.2)
        self.finish()
