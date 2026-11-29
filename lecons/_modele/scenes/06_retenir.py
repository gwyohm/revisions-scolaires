"""À retenir : carton final (trace écrite de la leçon), repris dans la fiche PDF. À remplacer."""
from manim import *

from components import LeconScene, RecapCard
from textes import t


class Retenir(LeconScene):
    def construct(self):
        card = RecapCard(t("retenir.points"))
        with self.voiceover(text=t("retenir.vo_01")) as tr:
            self.play(FadeIn(card.frame), Write(card.head), Create(card.rule), run_time=self.part(tr, 0.3))
            for row in card.rows:
                self.play(FadeIn(row, shift=RIGHT * 0.2), run_time=self.part(tr, 0.5 / len(card.rows)))
        self.wait(2)  # le carton reste un instant à l'écran
