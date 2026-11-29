"""Accroche : une question ou une situation concrète qui donne envie de savoir. À remplacer."""
from manim import *

import theme as th
from components import LeconScene
from textes import t


class Accroche(LeconScene):
    def construct(self):
        question = th.centered(t("accroche.question"), 28, size=th.SIZE_H2)
        with self.voiceover(text=t("accroche.vo_01")) as tr:
            self.play(Write(question), run_time=self.part(tr, 0.7))
        self.clear_all()
