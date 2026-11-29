"""Exemples résolus pas à pas. À remplacer."""
from manim import *

import theme as th
from components import Encadre, LeconScene
from textes import t


class Exemples(LeconScene):
    def construct(self):
        head = self.section_title(t("chapitre.03_exemples"), color=th.EXAMPLE)
        ex = Encadre(t("label.exemple"), t("exemples.exemple_1"), color=th.EXAMPLE)
        with self.voiceover(text=t("exemples.vo_01")) as tr:
            self.play(FadeIn(head), run_time=0.5)
            self.play(FadeIn(ex, shift=UP * 0.2), run_time=self.part(tr, 0.5))
        self.clear_all()
