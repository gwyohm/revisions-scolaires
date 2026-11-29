"""À retenir : les quatre étapes (reprises dans la fiche PDF)."""
from manim import *

import theme as th
from components import LeconScene, RecapCard
from textes import t


class Retenir(LeconScene):
    def construct(self):
        card = RecapCard(t("retenir.points"), wrap=48, size=th.SIZE_H2 - 6)
        with self.voiceover(text=t("retenir.vo_01")) as tr:
            self.play(FadeIn(card.frame), Write(card.head), Create(card.rule), run_time=1.0)
            for row in card.rows:
                self.play(FadeIn(row, shift=RIGHT * 0.2), run_time=max(0.4, self.part(tr, 0.6 / len(card.rows))))
        self.wait(2)  # le carton reste un instant à l'écran
