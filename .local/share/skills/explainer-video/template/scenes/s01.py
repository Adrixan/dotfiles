import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.cs import *  # noqa: E402,F403  (engine.base plus the CS helpers)


class S01(WScene):
    name = "s01_suche"      # must match the SCENES key in script.py
    silent_len = 5.0        # length while there is no narration yet

    def construct(self):
        # open on the hook: something is on screen at frame 0, before any wait
        arr = fit(array([2, 5, 8, 12, 16, 23, 38, 56], color=GREEN)).move_to(UP * 0.4)  # fit: 9:16 too
        self.add(arr)
        goal = label("Gesucht: 23", 0.5, MINT, weight=BOLD).next_to(arr, UP, buff=0.9)
        self.play(bloom(goal), run_time=0.6)

        self.cue("sortierten Liste", silent_at=1.6, off=-0.2)
        brace = Brace(arr, DOWN, color=MUTED)
        note = label("sortiert", 0.36, MUTED).next_to(brace, DOWN, buff=0.15)
        self.play(GrowFromCenter(brace), FadeIn(note), run_time=0.7)
        self.play(Indicate(arr[5], color=GREEN, scale_factor=1.15), run_time=0.9)
        self.finish()               # every scene ends with this
