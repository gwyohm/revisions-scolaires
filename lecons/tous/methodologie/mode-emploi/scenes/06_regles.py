"""Les règles : aucune donnée personnelle, tout est dessiné, la leçon fait foi."""
from manim import *

import theme as th
from components import LeconScene
from illustration import book, padlock, pencil
from textes import t


class Regles(LeconScene):
    def construct(self):
        cards = VGroup()
        for icon, key, color in ((padlock(1.1), "regles.perso", th.BAD), (pencil(1.3), "regles.dessine", th.WARNING),
                                 (book(1.2), "regles.lecon", th.DEFINITION)):
            frame = RoundedRectangle(width=4.2, height=3.8, corner_radius=th.CORNER, fill_color=th.SURFACE,
                                     fill_opacity=1, stroke_color=color, stroke_width=th.STROKE)
            icon.move_to(frame.get_center() + UP * 0.5)
            label = th.centered(t(key), width=14, size=th.SIZE_BODY, color=color, bold=True)
            label.next_to(icon, DOWN, buff=0.45)
            cards.add(VGroup(frame, icon, label))
        cards.arrange(RIGHT, buff=0.35).move_to(DOWN * 0.1)
        with self.voiceover(text=t("regles.vo_01")):
            self.wait_until_bookmark("trois")
            self.play(LaggedStart(*[Create(c[0]) for c in cards], lag_ratio=0.3), run_time=1.0)
            self.wait_until_bookmark("perso")
            self.play(FadeIn(cards[0][1:], shift=UP * 0.3), run_time=0.9)
        with self.voiceover(text=t("regles.vo_02")):
            self.wait_until_bookmark("dessine")
            self.play(FadeIn(cards[1][1:], shift=UP * 0.3), run_time=0.9)
            self.wait_until_bookmark("lecon")
            self.play(FadeIn(cards[2][1:], shift=UP * 0.3), run_time=0.9)
        self.clear_all()
