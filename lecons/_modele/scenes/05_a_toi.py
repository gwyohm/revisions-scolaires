"""À toi de jouer : énoncé, compte à rebours « mets sur pause », correction animée. À remplacer."""
from manim import *

import theme as th
from components import ChallengeBanner, Encadre, LeconScene, check_mark
from textes import t


class AToi(LeconScene):
    def construct(self):
        banner = ChallengeBanner()
        enonce = th.body(th.wrap(t("a_toi.enonce"), 40)).next_to(banner, DOWN, buff=1.0)
        with self.voiceover(text=t("a_toi.vo_01")) as tr:
            self.play(FadeIn(banner), run_time=0.5)
            self.play(Write(enonce), run_time=self.part(tr, 0.5))
        self.countdown(5)
        answer = Encadre(t("label.correction"), t("a_toi.reponse"), color=th.GOOD).next_to(enonce, DOWN, buff=0.8)
        tick = check_mark(0.4).next_to(answer, RIGHT, buff=0.3)
        with self.voiceover(text=t("a_toi.vo_02")) as tr:
            self.play(FadeIn(answer, shift=UP * 0.2), run_time=self.part(tr, 0.5))
            self.play(Create(tick), run_time=0.4)
        self.clear_all()
