"""Pièges et erreurs fréquentes. À remplacer."""
from manim import *

import theme as th
from components import LeconScene, WarningBox
from textes import t


class Pieges(LeconScene):
    def construct(self):
        head = self.section_title(t("chapitre.04_pieges"), color=th.WARNING)
        box = WarningBox(t("pieges.piege_1"))
        with self.voiceover(text=t("pieges.vo_01")) as tr:
            self.play(FadeIn(head), run_time=0.5)
            self.play(FadeIn(box, shift=UP * 0.2), run_time=self.part(tr, 0.5))
        self.clear_all()
