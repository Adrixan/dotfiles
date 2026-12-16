"""Clickable class slides (manim-slides): every next_slide() waits for a click or arrow key.
Build: .venv/bin/python make.py slides  ->  out/deck.html (one self-contained file for the beamer).
Present live instead: .venv/bin/manim-slides present Deck
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from manim_slides import Slide  # noqa: E402

from engine.cs import *  # noqa: E402,F403

config.background_opacity = 1.0   # slides are not composited: render the background directly
config.background_color = BG


class Deck(Slide):
    def construct(self):
        title = heading("Wie kommt ein Paket sicher an?", 0.6).to_edge(UP, buff=0.6)
        laptop = device("Laptop", "client", sub="192.168.1.20").move_to(LEFT * 4.6)
        router = device("Router", "router").move_to(ORIGIN)
        server = device("Webserver", "server", sub="443/tcp").move_to(RIGHT * 4.6)
        wires = VGroup(link(laptop, router), link(router, server))
        self.play(FadeIn(title), FadeIn(laptop), FadeIn(router), FadeIn(server), Create(wires))
        self.next_slide()

        pkt = packet("GET /")
        self.play(FadeIn(pkt.move_to(laptop)))
        self.play(send(pkt, laptop, router, run_time=0.8))
        self.play(send(pkt, router, server, run_time=0.8))
        self.play(FadeOut(pkt, scale=0.6), run_time=0.3)
        self.next_slide()

        spy = device("Mithörer", "attacker").move_to(DOWN * 2.4)
        tap = link(router, spy, color=RED, dashed=True)
        warn = warn_badge("Klartext kann mitgelesen werden").to_edge(DOWN, buff=0.4).shift(RIGHT * 3.2)
        self.play(FadeIn(spy), Create(tap), FadeIn(warn))
        self.next_slide()

        lock = padlock(GREEN, size=0.7).next_to(server, UP, buff=0.3)
        key = key_icon(YELLOW, size=0.6).next_to(laptop, DOWN, buff=0.3)
        zone = trust_boundary([laptop, key], "dein Gerät")
        self.play(FadeOut(warn), FadeIn(lock), FadeIn(key), Create(zone))
        sealed = VGroup(packet("a3f9…", GREEN), padlock(GREEN, size=0.3)).arrange(RIGHT, buff=0.08)
        self.play(FadeIn(sealed.move_to(laptop)))
        self.play(send(sealed, laptop, server, run_time=1.4))
        self.play(FadeOut(sealed, scale=0.6), run_time=0.3)
        bits_row = bits("01000001").to_edge(DOWN, buff=0.5)
        self.play(FadeIn(bits_row))
