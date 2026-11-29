"""Accroche : l'enfant seul devant son cahier ; le projet en fait une vidéo et une fiche."""
from manim import *

import theme as th
from components import LeconScene
from illustration import fiche_icon, notebook, video_icon
from textes import t


class Accroche(LeconScene):
    def construct(self):
        book = notebook("accroche.cahier").scale(1.3).move_to(ORIGIN)
        with self.voiceover(text=t("accroche.vo_01")):
            self.wait_until_bookmark("enfant")
            self.play(FadeIn(book, shift=UP * 0.3), run_time=1.0)
            self.wait_until_bookmark("seul")
            self.play(Indicate(book[2], color=th.DEFINITION), run_time=1.0)

        vid = video_icon(4.4).move_to(RIGHT * 2.6 + UP * 1.3)
        lab_v = th.body(t("accroche.video"), size=th.SIZE_BODY, color=th.MUTED).next_to(vid, DOWN, buff=0.2)
        fic = fiche_icon(1.1).move_to(RIGHT * 2.4 + DOWN * 2.0)
        lab_f = th.body(t("accroche.fiche"), size=th.SIZE_BODY, color=th.MUTED).next_to(fic, DOWN, buff=0.2)
        with self.voiceover(text=t("accroche.vo_02")):
            self.play(book.animate.scale(0.75).move_to(LEFT * 4.3), run_time=0.8)
            self.wait_until_bookmark("video")
            a1 = Arrow(LEFT * 2.6 + UP * 0.3, vid.get_left() + LEFT * 0.15, color=th.INK, stroke_width=5)
            self.play(GrowArrow(a1), FadeIn(vid, shift=RIGHT * 0.3), FadeIn(lab_v), run_time=1.1)
            self.wait_until_bookmark("fiche")
            a2 = Arrow(LEFT * 2.6 + DOWN * 0.5, fic.get_left() + LEFT * 0.15, color=th.INK, stroke_width=5)
            self.play(GrowArrow(a2), FadeIn(fic, shift=RIGHT * 0.3), FadeIn(lab_f), run_time=1.1)
        self.clear_all()
